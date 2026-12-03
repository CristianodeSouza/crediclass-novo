"""Contrato executável da auditoria real do Template Itaú Imóveis.

Estes testes carregam o index.html e o app.js COMPLETOS num Chrome headless
(sem recortar funções), injetam a seleção do Motor 360 a partir da fixture
`itau_imovel_audit_ef1043.json` e executam o fluxo real:

    renderFinancialStudySummary()  ->  approveCurrentFinancialStudy()
    -> payload POST /financial-studies (snapshot + document_html)
    -> aba Configurações > Templates do Estudo

A fixture reproduz exatamente o estudo EF-1043122026-1CC89E8682 aprovado em
produção com o commit e5b4a26 (mesmos 11 data-audit-key e mesmos valores), e
uma variante com DUAS COTAS NO MESMO CENÁRIO e lances manuais diferentes.

Regra para quem implementa: faça estes testes passarem SEM alterá-los. Se um
teste estiver objetivamente errado, documente o motivo no PR; não o enfraqueça.

CONTRATO
--------
HTML do estudo
  data-audit-key  chave base, existente em STUDY_FIELD_REGISTRY.
  data-audit-id   identificador único da instância:
                    consolidado ........ <key>
                    por cenário ........ <key>:<cenário>
                    por cota ........... <key>:<grupo>:<cenário>:<índice 1..n>
                    por perfil ......... <key>:<perfil>
                  <cenário> ∈ {without_embedded, with_embedded}

snapshot.audit_values  (indexado por data-audit-id)
  key             chave base
  display         idêntico ao textContent.trim() do elemento
  value           número no padrão interno do app (R$ em reais, % como fração
                  0.15 -> "15%", meses em meses); null somente se "Não informado"
  unit            "R$" | "%" | "% a.a." | "meses"
  scope           "consolidado" | "cenário" | "cota" | "perfil" | "grupo"
  status          "EXTRAÍDO DO MOTOR" | "INFORMADO PELO OPERADOR" | "CALCULADO" | "ESTIMADO"
  source, formula texto da regra
  formula_applied fórmula com os números reais substituídos (CALCULADO/ESTIMADO)
  inputs          lista de operandos:
                    {name, value (número), unit, group, scenario, quota_index}
                    scenario/quota_index podem ser null quando o operando é do grupo
  group, scenario, quota_index (instâncias por cota) / profile (por perfil)
  registry_version
"""

from __future__ import annotations

import json
import os
import re
import shutil
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

import pytest

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "backend" / "static"
FIXTURE = json.loads((ROOT / "tests" / "fixtures" / "itau_imovel_audit_ef1043.json").read_text(encoding="utf-8"))
ORIGIN = "https://crediclass.test"
SCENARIOS = ("without_embedded", "with_embedded")
STATUSES = {"EXTRAÍDO DO MOTOR", "INFORMADO PELO OPERADOR", "CALCULADO", "ESTIMADO"}
NUMERIC_UNITS = {"R$", "%", "% a.a.", "meses"}

REQUIRED_KEYS = {
    # consolidado (Quadro Resumo)
    "quadro_resumo.carta_credito", "quadro_resumo.lance_embutido", "quadro_resumo.lance_manual",
    "quadro_resumo.lance_total", "quadro_resumo.parcela_inicial", "quadro_resumo.prazo",
    "quadro_resumo.taxa_adm_ano", "quadro_resumo.taxa_adm_total", "quadro_resumo.fundo_reserva_ano",
    "quadro_resumo.fundo_reserva_total", "quadro_resumo.taxa_adm_valor", "quadro_resumo.sorteio.prazo",
    # por cota (tabela "Discriminação pormenorizada das cotas")
    "quadro_resumo.cota.carta_contratada", "quadro_resumo.cota.credito_liquido",
    "quadro_resumo.cota.parcela_inicial", "quadro_resumo.cota.parcela_pos",
    "quadro_resumo.cota.lance_manual", "quadro_resumo.cota.lance_embutido",
    "quadro_resumo.cota.lance_total", "quadro_resumo.cota.saldo_devedor", "quadro_resumo.cota.prazo",
    # perfis de contemplação (linhas do Lance Livre)
    "quadro_resumo.perfil.percentual", "quadro_resumo.perfil.recurso_proprio",
    "quadro_resumo.perfil.carta_disponivel", "quadro_resumo.perfil.parcela_reduzida",
    "quadro_resumo.perfil.prazo",
}
QUOTA_ID = re.compile(r"^(?P<key>quadro_resumo\.cota\.[a-z_]+):(?P<group>[^:]+):(?P<scenario>without_embedded|with_embedded):(?P<index>[1-9]\d*)$")


# --------------------------------------------------------------------------- harness

SETUP_JS = """({ fixture, selection }) => {
  const sel = fixture.selections[selection];
  const items = fixture.items.map((base) => ({
    ...base,
    historico_12_meses: fixture.history_bids.map((bid, i) => ({ mes: `2026-${String(i + 1).padStart(2, "0")}`, menor_lance: bid, qtd_contemplacoes: 2 })),
    cenarios: ["without_embedded", "with_embedded"].map((id) => ({ id, perfis_contemplacao: fixture.profiles.map((p) => ({ ...p })) })),
  }));
  investorState.result = { audit_id: "AUDIT-FIXTURE", engine_version: "4.0.259", rules_version: "RFC-001-architecture-v4.0", items, final_items: items };
  investorState.analysisKey = `fixture-${selection}`;
  investorState.buildIdentity = { version: "test", commit: "commit-loaded-in-page" };
  investorState.selectedGroupIds.clear();
  for (const name of ["selectedScenarioIds", "quotaCounts", "selectedCredits", "manualBids", "selectedGroupData"]) investorState[name].clear();
  motor360QuotaReview.clear();
  for (const item of items) {
    const key = motor360GroupKey(item); const s = sel[item.grupo];
    investorState.selectedGroupIds.add(key);
    investorState.selectedGroupData.set(key, item);
    investorState.selectedScenarioIds.set(key, Object.keys(s.quotas).filter((id) => s.quotas[id] > 0));
    investorState.quotaCounts.set(key, { ...s.quotas });
    investorState.selectedCredits.set(key, { ...s.credits });
    investorState.manualBids.set(key, { without_embedded: [...s.bids.without_embedded], with_embedded: [...s.bids.with_embedded] });
  }
  renderFinancialStudySummary();
  return activeStudyItems().length;
}"""

DOM_JS = """(selector) => [...document.querySelectorAll(selector + " [data-audit-key]")].map((n) => ({
  key: n.getAttribute("data-audit-key"), id: n.getAttribute("data-audit-id"), text: n.textContent.trim(),
}))"""

APPROVE_JS = """async ({ healthCommit }) => {
  const posts = [];
  window.confirm = () => true;
  window.apiGet = async (path) => path.startsWith("/health")
    ? { status: "ok", version: "test", commit: healthCommit }
    : { success: true, items: [], data: {} };
  window.apiPost = async (path, body) => { posts.push({ path, body: JSON.parse(JSON.stringify(body)) }); return { success: true, id: "EF-TEST", study: { id: "EF-TEST" } }; };
  let error = null;
  try { await approveCurrentFinancialStudy({ automatic: true }); } catch (e) { error = String(e && e.message || e); }
  const post = posts.find((entry) => entry.path === "/financial-studies");
  return { posted: !!post, payload: post ? post.body : null, error };
}"""

PARSE_HTML_JS = """(html) => {
  const doc = new DOMParser().parseFromString(html, "text/html");
  return [...doc.querySelectorAll("[data-audit-key]")].map((n) => ({ key: n.getAttribute("data-audit-key"), id: n.getAttribute("data-audit-id"), text: n.textContent.trim() }));
}"""

REGISTRY_JS = """() => STUDY_FIELD_REGISTRY.map((entry) => Array.isArray(entry)
  ? { key: entry[0], unit: entry[4], scope: entry[5], fn: entry[6] }
  : { key: entry.key, unit: entry.unit, scope: entry.scope, fn: entry.functionName })"""

TAB_JS = """async ({ mode, study }) => {
  let calls = 0;
  window.apiGet = async (path) => {
    if (!path.startsWith("/financial-studies/latest")) return { success: true, items: [] };
    calls += 1;
    if (mode === "error") throw new Error("HTTP 503: falha simulada");
    return { success: true, study: mode === "empty" ? null : study, cached: false };
  };
  studyTemplateLatestStudyLoaded = false;
  await loadLatestItauStudyAudit();
  await new Promise((resolve) => setTimeout(resolve, 50));
  const block = document.querySelector("[data-study-template-latest-study]");
  const retry = [...block.querySelectorAll("button")].find((b) => /tentar novamente/i.test(b.textContent));
  let callsAfterRetry = null;
  if (retry) { retry.click(); await new Promise((resolve) => setTimeout(resolve, 100)); callsAfterRetry = calls; }
  const rows = [...document.querySelectorAll("#configTemplatesEstudo [data-audit-id]")].map((n) => ({ id: n.getAttribute("data-audit-id"), text: n.textContent.replace(/\\s+/g, " ").trim() }));
  return { text: block.textContent.replace(/\\s+/g, " ").trim(), rows, calls, hasRetry: !!retry, callsAfterRetry };
}"""


def _chrome() -> str | None:
    for path in (os.environ.get("CHROME_BIN"), shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chrome"),
                 r"C:\Program Files\Google\Chrome\Application\chrome.exe", "/usr/bin/google-chrome", "/usr/bin/chromium"):
        if path and Path(path).is_file():
            return path
    return None


def _skip_or_fail(reason: str):
    if os.environ.get("REQUIRE_AUDIT_BROWSER") == "1":
        pytest.fail(reason)
    pytest.skip(reason)


@pytest.fixture(scope="module")
def browser():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        _skip_or_fail("playwright não instalado (pip install playwright)")
    chrome = _chrome()
    if not chrome:
        _skip_or_fail("Chrome/Chromium não encontrado; defina CHROME_BIN")
    with sync_playwright() as pw:
        instance = pw.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        yield instance
        instance.close()


def _serve(route):
    path = route.request.url.split(ORIGIN, 1)[1].split("?", 1)[0]
    if path.startswith("/api/"):
        return route.fulfill(status=200, content_type="application/json", body=json.dumps({"success": True, "items": []}))
    target = STATIC / "index.html" if path in ("", "/") else ROOT / "backend" / path.lstrip("/")
    return route.fulfill(path=str(target)) if target.is_file() else route.fulfill(status=404, body="")


class App:
    def __init__(self, browser):
        self.page = browser.new_page()
        self.errors: list[str] = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.route(lambda url: not url.startswith(ORIGIN), lambda route: route.abort())
        self.page.route(f"{ORIGIN}/**", _serve)
        self.page.goto(f"{ORIGIN}/")
        self.page.wait_for_function("typeof renderFinancialStudySummary === 'function'")

    def render(self, selection: str) -> list[dict]:
        count = self.page.evaluate(SETUP_JS, {"fixture": FIXTURE, "selection": selection})
        assert count == 2, f"fixture deveria ativar 2 grupos, ativou {count}"
        return self.page.evaluate(DOM_JS, "#financialStudyPart4Content")

    def approve(self, health_commit: str = "commit-loaded-in-page") -> dict:
        return self.page.evaluate(APPROVE_JS, {"healthCommit": health_commit})

    def parse_html(self, html: str) -> list[dict]:
        return self.page.evaluate(PARSE_HTML_JS, html)

    def registry(self) -> list[dict]:
        return self.page.evaluate(REGISTRY_JS)

    def tab(self, mode: str, study: dict | None = None) -> dict:
        return self.page.evaluate(TAB_JS, {"mode": mode, "study": study})


@pytest.fixture()
def app(browser):
    instance = App(browser)
    yield instance
    assert not instance.errors, f"erros de JavaScript na página: {instance.errors}"
    instance.page.close()


def _approved(app: App, selection: str) -> tuple[list[dict], dict, list[dict]]:
    """Renderiza, aprova e devolve (nós do DOM ao vivo, snapshot enviado, nós do document_html enviado)."""
    live = app.render(selection)
    result = app.approve()
    assert result["posted"], f"aprovação não enviou POST /financial-studies: {result['error']}"
    snapshot = result["payload"]["snapshot"]
    saved = app.parse_html(result["payload"]["document_html"])
    return live, snapshot, saved


def _num(display: str) -> tuple[float, int]:
    """'R$ 1.799,08' -> (1799.08, 2); '1,07%' -> (1.07, 2); '168,7 meses' -> (168.7, 1)."""
    text = display.replace("\xa0", " ")
    match = re.search(r"-?\d{1,3}(?:\.\d{3})*(?:,\d+)?|-?\d+(?:,\d+)?", text)
    assert match, f"display sem número: {display!r}"
    token = match.group(0)
    decimals = len(token.split(",")[1]) if "," in token else 0
    return float(token.replace(".", "").replace(",", ".")), decimals


def _by_id(snapshot: dict) -> dict:
    values = snapshot.get("audit_values") or {}
    assert isinstance(values, dict) and values, "snapshot.audit_values ausente ou vazio"
    return values


# --------------------------------------------------------------------------- 1. registro e marcação

@pytest.mark.slice_b
def test_registry_declares_every_required_key(app):
    keys = {entry["key"] for entry in app.registry()}
    missing = sorted(REQUIRED_KEYS - keys)
    assert not missing, f"STUDY_FIELD_REGISTRY sem as chaves obrigatórias: {missing}"


@pytest.mark.slice_b
def test_registry_entries_are_complete(app):
    incomplete = [entry["key"] for entry in app.registry() if not (entry["unit"] and entry["scope"] and entry["fn"])]
    assert not incomplete, f"entradas do registro sem unidade, escopo ou função: {incomplete}"


@pytest.mark.parametrize("selection", ["real_ef1043", "two_quotas_same_scenario"])
@pytest.mark.slice_b
def test_every_registry_key_is_rendered_and_every_rendered_key_is_registered(app, selection):
    rendered = {node["key"] for node in app.render(selection)}
    registry = {entry["key"] for entry in app.registry()}
    assert not sorted(rendered - registry), f"data-audit-key fora do registro: {sorted(rendered - registry)}"
    assert not sorted(registry - rendered), f"chaves do registro que não aparecem no Quadro Resumo: {sorted(registry - rendered)}"


@pytest.mark.slice_b
def test_every_value_cell_of_the_summary_is_keyed(app):
    app.render("real_ef1043")
    unkeyed = app.page.evaluate("""() => {
      const root = document.getElementById("financialStudyPart4Content");
      const cells = [
        ...root.querySelectorAll(".financial-study-part4-standard-metric strong"),
        ...root.querySelectorAll(".financial-study-part4-standard-charge-grid b"),
        ...root.querySelectorAll(".financial-study-part4-standard-lottery td"),
        ...root.querySelectorAll(".financial-study-part4-quota-table tbody td"),
        ...[...root.querySelectorAll("[data-summary-profile] td")].filter((td, i, all) => td.cellIndex !== 1),
      ];
      const hasDigit = (el) => /\\d/.test(el.textContent);
      return cells.filter(hasDigit)
        .filter((cell) => !cell.matches("[data-audit-key]") && !cell.querySelector("[data-audit-key]"))
        .map((cell) => `${cell.closest("tr, div")?.className || "?"} :: ${cell.textContent.trim()}`);
    }""")
    assert not unkeyed, "valores do Quadro Resumo sem data-audit-key:\n" + "\n".join(unkeyed)


@pytest.mark.parametrize("selection", ["real_ef1043", "two_quotas_same_scenario"])
@pytest.mark.slice_c
def test_audit_ids_are_unique_and_quota_ids_identify_group_scenario_and_index(app, selection):
    nodes = app.render(selection)
    ids = [node["id"] for node in nodes]
    assert all(ids), f"nós sem data-audit-id: {[n['key'] for n in nodes if not n['id']]}"
    duplicates = sorted({value for value in ids if ids.count(value) > 1})
    assert not duplicates, f"data-audit-id repetido (valores se sobrescrevem no snapshot): {duplicates}"
    for node in nodes:
        if node["key"].startswith("quadro_resumo.cota."):
            match = QUOTA_ID.match(node["id"] or "")
            assert match and match["key"] == node["key"], f"id por cota fora do padrão <key>:<grupo>:<cenário>:<índice>: {node['id']!r}"
            assert match["group"] in {"40086", "40098"}


# --------------------------------------------------------------------------- 2. snapshot = HTML

@pytest.mark.parametrize("selection", ["real_ef1043", "two_quotas_same_scenario"])
@pytest.mark.slice_b
def test_snapshot_ids_match_saved_html_and_display_equals_text(app, selection):
    live, snapshot, saved = _approved(app, selection)
    values = _by_id(snapshot)
    saved_ids = {node["id"]: node["text"] for node in saved}
    assert saved_ids == {node["id"]: node["text"] for node in live}, "document_html salvo difere do Quadro Resumo renderizado"
    assert set(values) == set(saved_ids), (
        f"ids só no HTML: {sorted(set(saved_ids) - set(values))}; ids só no snapshot: {sorted(set(values) - set(saved_ids))}")
    divergent = {key: (entry.get("display"), saved_ids[key]) for key, entry in values.items() if entry.get("display") != saved_ids[key]}
    assert not divergent, f"display diferente do textContent: {divergent}"


@pytest.mark.slice_b
def test_snapshot_reflects_only_the_last_rendered_selection(app):
    app.render("two_quotas_same_scenario")
    _, snapshot, saved = _approved(app, "real_ef1043")
    assert set(_by_id(snapshot)) == {node["id"] for node in saved}
    assert not [key for key in _by_id(snapshot) if key.endswith(":40086:without_embedded:2")], "sobrou cota da seleção anterior no snapshot"


# --------------------------------------------------------------------------- 3. valores brutos, operandos e status

@pytest.mark.parametrize("selection", ["real_ef1043", "two_quotas_same_scenario"])
@pytest.mark.slice_b
def test_values_are_numbers_consistent_with_display(app, selection):
    _, snapshot, _ = _approved(app, selection)
    problems = []
    for audit_id, entry in _by_id(snapshot).items():
        unit, value, display = entry.get("unit"), entry.get("value"), entry.get("display") or ""
        if unit not in NUMERIC_UNITS:
            problems.append(f"{audit_id}: unidade inválida {unit!r}")
            continue
        if "Não informado" in display:
            if value is not None:
                problems.append(f"{audit_id}: display 'Não informado' com value {value!r}")
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            problems.append(f"{audit_id}: value não numérico {value!r}")
            continue
        shown, decimals = _num(display)
        scale = 100 if unit in {"%", "% a.a."} else 1
        tolerance = 0.5 * 10 ** (-decimals) + 1e-9
        if abs(value * scale - shown) > tolerance:
            problems.append(f"{audit_id}: value {value} não corresponde ao display {display!r}")
    assert not problems, "\n".join(problems)


@pytest.mark.parametrize("selection", ["real_ef1043", "two_quotas_same_scenario"])
@pytest.mark.slice_b
def test_calculated_and_estimated_entries_carry_identified_operands(app, selection):
    _, snapshot, _ = _approved(app, selection)
    problems = []
    for audit_id, entry in _by_id(snapshot).items():
        status = entry.get("status")
        if status not in STATUSES:
            problems.append(f"{audit_id}: status {status!r} fora de {sorted(STATUSES)}")
        if not entry.get("source") or not entry.get("formula") or not entry.get("scope") or not entry.get("registry_version"):
            problems.append(f"{audit_id}: faltam source/formula/scope/registry_version")
        if entry.get("key", "").startswith("quadro_resumo.cota."):
            match = QUOTA_ID.match(audit_id)
            if not match or (entry.get("group"), entry.get("scenario"), entry.get("quota_index")) != (match["group"], match["scenario"], int(match["index"])):
                problems.append(f"{audit_id}: group/scenario/quota_index ausentes ou divergentes do id")
        if status in {"CALCULADO", "ESTIMADO"}:
            inputs = entry.get("inputs")
            if not isinstance(inputs, list) or not inputs:
                problems.append(f"{audit_id}: {status} sem operandos (inputs={inputs!r})")
                continue
            if not re.search(r"\d", entry.get("formula_applied") or ""):
                problems.append(f"{audit_id}: formula_applied sem os números reais")
            for operand in inputs:
                missing = [field for field in ("name", "value", "unit", "group", "scenario", "quota_index") if field not in operand]
                if missing or not isinstance(operand.get("value"), (int, float)) or not operand.get("unit") or not operand.get("group"):
                    problems.append(f"{audit_id}: operando cru ou incompleto {operand!r}")
    assert not problems, "\n".join(problems)


@pytest.mark.slice_b
def test_status_classification(app):
    _, snapshot, _ = _approved(app, "real_ef1043")
    values = _by_id(snapshot)
    expected = {
        "quadro_resumo.lance_manual": "INFORMADO PELO OPERADOR",
        "quadro_resumo.taxa_adm_ano": "ESTIMADO",
        "quadro_resumo.fundo_reserva_ano": "ESTIMADO",
        "quadro_resumo.taxa_adm_total": "EXTRAÍDO DO MOTOR",
        "quadro_resumo.fundo_reserva_total": "EXTRAÍDO DO MOTOR",
        "quadro_resumo.taxa_adm_valor": "CALCULADO",
        "quadro_resumo.cota.parcela_pos": "CALCULADO",
        "quadro_resumo.cota.lance_manual": "INFORMADO PELO OPERADOR",
    }
    wrong = {}
    for key, status in expected.items():
        for audit_id, entry in values.items():
            if entry.get("key") == key and entry.get("status") != status:
                wrong[audit_id] = (entry.get("status"), status)
    present = {entry.get("key") for entry in values.values()}
    missing = sorted(set(expected) - present)
    assert not missing and not wrong, f"chaves ausentes: {missing}; status errados (atual, esperado): {wrong}"


# --------------------------------------------------------------------------- 4. números do estudo real EF-1043

@pytest.mark.slice_b
def test_real_study_values_match_production_study(app):
    _, snapshot, _ = _approved(app, "real_ef1043")
    values = _by_id(snapshot)
    expected = FIXTURE["fixture_metadata"]["expected_real_totals"]
    checks = {
        "quadro_resumo.carta_credito": expected["carta_credito"],
        "quadro_resumo.lance_embutido": expected["lance_embutido"],
        "quadro_resumo.lance_manual": expected["lance_manual"],
        "quadro_resumo.lance_total": expected["lance_total"],
        "quadro_resumo.parcela_inicial": expected["parcela_inicial"],
        "quadro_resumo.taxa_adm_valor": expected["taxa_adm_valor"],
        "quadro_resumo.prazo": expected["prazo_medio"],
        "quadro_resumo.sorteio.prazo": expected["sorteio_prazo"],
        "quadro_resumo.taxa_adm_total": 0.15,
        "quadro_resumo.fundo_reserva_total": 0.02,
    }
    for quota, amount in expected["parcela_pos_por_cota"].items():
        group, scenario, index = quota.split("|")
        checks[f"quadro_resumo.cota.parcela_pos:{group}:{scenario}:{index}"] = amount
    for quota, amount in expected["saldo_por_cota"].items():
        group, scenario, index = quota.split("|")
        checks[f"quadro_resumo.cota.saldo_devedor:{group}:{scenario}:{index}"] = amount
    wrong = {audit_id: (values.get(audit_id, {}).get("value"), amount) for audit_id, amount in checks.items()
             if not isinstance(values.get(audit_id, {}).get("value"), (int, float)) or abs(values[audit_id]["value"] - amount) > 0.005}
    assert not wrong, f"valores divergentes do estudo EF-1043 (atual, esperado): {json.dumps(wrong, ensure_ascii=False, indent=1)}"
    annual = values.get("quadro_resumo.taxa_adm_ano", {}).get("value")
    assert isinstance(annual, (int, float)) and 0.15 * 12 / 170 <= annual <= 0.15 * 12 / 168, f"taxa ADM ao ano fora do intervalo dos grupos: {annual}"


@pytest.mark.parametrize("selection", ["real_ef1043", "two_quotas_same_scenario"])
@pytest.mark.slice_c
def test_post_contemplation_installment_is_reproducible_from_its_operands(app, selection):
    _, snapshot, _ = _approved(app, selection)
    entries = {audit_id: entry for audit_id, entry in _by_id(snapshot).items() if entry.get("key") == "quadro_resumo.cota.parcela_pos"}
    assert entries, "nenhuma parcela pós-contemplação por cota no snapshot"
    for audit_id, entry in entries.items():
        operands = {operand["name"]: operand["value"] for operand in entry.get("inputs") or []}
        missing = {"saldo_devedor", "parcela_inicial", "lance_total", "prazo"} - set(operands)
        assert not missing, f"{audit_id}: operandos ausentes {sorted(missing)}"
        recomputed = round((operands["saldo_devedor"] - operands["parcela_inicial"] - operands["lance_total"]) / (operands["prazo"] - 1), 2)
        assert abs(recomputed - entry["value"]) <= 0.005, f"{audit_id}: operandos dão {recomputed}, snapshot diz {entry['value']}"


@pytest.mark.parametrize("key", ["quadro_resumo.carta_credito", "quadro_resumo.lance_manual", "quadro_resumo.lance_embutido",
                                 "quadro_resumo.lance_total", "quadro_resumo.parcela_inicial"])
@pytest.mark.slice_b
def test_consolidated_sums_equal_the_sum_of_their_quota_operands(app, key):
    _, snapshot, _ = _approved(app, "two_quotas_same_scenario")
    entry = _by_id(snapshot).get(key)
    assert entry, f"{key} ausente do snapshot"
    inputs = entry.get("inputs") or []
    assert len(inputs) == 3, f"{key}: esperados 3 operandos (2 cotas do 40086 sem embutido + 1 do 40098 com embutido), veio {inputs!r}"
    identities = sorted((operand.get("group"), operand.get("scenario"), operand.get("quota_index")) for operand in inputs)
    assert identities == [("40086", "without_embedded", 1), ("40086", "without_embedded", 2), ("40098", "with_embedded", 1)], identities
    assert abs(sum(operand["value"] for operand in inputs) - entry["value"]) <= 0.01


# --------------------------------------------------------------------------- 5. duas cotas no mesmo cenário

@pytest.mark.slice_c
def test_two_quotas_in_the_same_scenario_are_audited_individually(app):
    _, snapshot, _ = _approved(app, "two_quotas_same_scenario")
    values = _by_id(snapshot)
    expected = {
        "quadro_resumo.cota.lance_manual:40086:without_embedded:1": 380000.00,
        "quadro_resumo.cota.lance_manual:40086:without_embedded:2": 120000.00,
        "quadro_resumo.cota.lance_embutido:40086:without_embedded:1": 0.00,
        "quadro_resumo.cota.lance_total:40086:without_embedded:2": 120000.00,
        "quadro_resumo.cota.saldo_devedor:40086:without_embedded:1": 684520.20,
        "quadro_resumo.cota.saldo_devedor:40086:without_embedded:2": 684520.20,
        "quadro_resumo.cota.parcela_inicial:40086:without_embedded:2": 4074.52,
        "quadro_resumo.cota.parcela_pos:40086:without_embedded:1": 1799.08,
        "quadro_resumo.cota.parcela_pos:40086:without_embedded:2": 3355.96,
        "quadro_resumo.cota.prazo:40086:without_embedded:2": 168,
        "quadro_resumo.cota.parcela_pos:40098:with_embedded:1": 526.24,
        "quadro_resumo.lance_manual": 670000.00,
        "quadro_resumo.carta_credito": 1470120.00,
    }
    wrong = {audit_id: (values.get(audit_id, {}).get("value"), amount) for audit_id, amount in expected.items()
             if not isinstance(values.get(audit_id, {}).get("value"), (int, float)) or abs(values[audit_id]["value"] - amount) > 0.005}
    assert not wrong, f"cotas individuais divergentes (atual, esperado): {json.dumps(wrong, ensure_ascii=False, indent=1)}"


# --------------------------------------------------------------------------- 6. aba Configurações > Templates do Estudo

def _study_for_tab(app: App) -> dict:
    _, snapshot, _ = _approved(app, "real_ef1043")
    result = app.approve()
    return {"id": "EF-TEST", "client_name": "Cliente fixture", "approved_at": "2026-12-01T13:41:25+00:00", "status": "Aprovado",
            "snapshot": snapshot, "document_html": result["payload"]["document_html"]}


@pytest.mark.slice_e
def test_templates_tab_shows_only_snapshot_values_without_recalculating(app):
    study = _study_for_tab(app)
    tampered = deepcopy(study)
    for group in tampered["snapshot"].get("groups") or []:
        for contract in group.get("contracts") or []:
            for field in ("contracted_credit", "liquid_credit", "embedded_bid", "own_bid", "total_bid", "initial_installment",
                          "post_contemplation_installment", "remaining_balance"):
                if isinstance(contract.get(field), (int, float)):
                    contract[field] *= 10
    tab = app.tab("found", tampered)
    assert "20.493.080,00" not in tab["text"], "a aba somou contratos do snapshot (recálculo paralelo) em vez de exibir audit_values"
    assert "anterior à auditoria" not in tab["text"], "a aba chama de 'estudo anterior' um snapshot que tem audit_values"
    values = _by_id(study["snapshot"])
    rows = {row["id"]: row["text"] for row in tab["rows"]}
    missing = sorted(set(values) - set(rows))
    assert not missing, f"linhas da aba sem data-audit-id para estes valores do snapshot: {missing}"
    wrong = {audit_id: values[audit_id]["display"] for audit_id in values if values[audit_id]["display"] not in rows[audit_id]
             or values[audit_id]["status"] not in rows[audit_id]}
    assert not wrong, f"linhas da aba sem o display ou o status salvos: {wrong}"
    for audit_id, text in rows.items():
        match = QUOTA_ID.match(audit_id)
        if match:
            assert match["group"] in text and f"Cota {match['index']}" in text and re.search("embutido", text, re.I), \
                f"linha por cota sem grupo/cenário/cota legíveis: {audit_id} -> {text}"


@pytest.mark.slice_e
def test_templates_tab_distinguishes_error_empty_and_offers_retry(app):
    error = app.tab("error")
    assert re.search(r"não foi possível", error["text"], re.I) and not re.search(r"nenhum estudo", error["text"], re.I), error["text"]
    assert error["hasRetry"], "estado de erro sem botão 'Tentar novamente' (Entrega 8 do plano de correções)"
    assert error["callsAfterRetry"] == error["calls"] + 1, "o botão 'Tentar novamente' não refez a consulta"
    empty = app.tab("empty")
    assert re.search(r"nenhum estudo", empty["text"], re.I) and not re.search(r"não foi possível", empty["text"], re.I), empty["text"]


@pytest.mark.slice_e
def test_templates_tab_is_read_only(app):
    app.tab("found", _study_for_tab(app))
    controls = app.page.evaluate("""() => [...document.querySelectorAll('#configTemplatesEstudo input, #configTemplatesEstudo select, #configTemplatesEstudo textarea, #configTemplatesEstudo [contenteditable="true"], #configTemplatesEstudo button')]
      .map((el) => `${el.tagName}:${el.type || ''}:${el.textContent.trim()}`)
      .filter((label) => !/tentar novamente/i.test(label))""")
    assert not controls, f"controles na aba Templates (deve ser somente leitura): {controls}"


# --------------------------------------------------------------------------- 7. trava de commit na aprovação

@pytest.mark.slice_f
def test_approval_is_blocked_when_page_commit_differs_from_server(app):
    app.render("real_ef1043")
    same = app.approve("commit-loaded-in-page")
    assert same["posted"], f"controle positivo falhou: com o mesmo commit a aprovação deveria enviar o POST ({same['error']})"
    app.render("real_ef1043")
    stale = app.approve("commit-newer-on-server")
    assert not stale["posted"], "aprovação enviada com o JS antigo carregado: compare investorState.buildIdentity.commit com GET /health antes do POST"


# --------------------------------------------------------------------------- 8. rota /api/financial-studies/latest

def _call_latest(list_return=None, list_error=None, studies=None, require_audit=True):
    from backend import main
    main._LATEST_STUDY_CACHE.clear()
    side = {"side_effect": list_error} if list_error else {"return_value": list_return or []}
    with patch("backend.main.financial_studies.list_studies", **side), \
         patch("backend.main.financial_studies.get_study", side_effect=lambda study_id: (studies or {}).get(study_id)):
        return main.latest_financial_study(None, administrator="", asset_type="", template_id="financial-study-itau-imovel-v1", status="Aprovado", require_audit=require_audit)


def _complete_audit():
    import json
    from pathlib import Path
    manifest = json.loads((Path(__file__).parents[1] / "templates/manifests/financial-study-itau-imovel-v1.json").read_text(encoding="utf-8"))
    return {
        field["key"]: {"key": field["key"], "value": 1, "display": "1", "inputs": {"source": 1}}
        for field in manifest["fields"]
        if field.get("scope") == "consolidado"
    }


def _candidate(study_id, approved_at, template_id="financial-study-itau-imovel-v1", audit_values=None, asset="Imóvel"):
    snapshot = {"template_id": template_id, "groups": [{"administrator": "ITAÚ", "asset_type": asset}]}
    if audit_values is not None:
        snapshot["audit_values"] = audit_values
    return {"id": study_id, "approved_at": approved_at, "status": "Aprovado", "snapshot": snapshot}


@pytest.mark.backend
def test_latest_skips_studies_without_audit_values():
    good = _candidate("EF-OLD-AUDITED", "2026-12-01T10:00:00+00:00", audit_values=_complete_audit())
    candidates = [
        _candidate("EF-NEW-NO-AUDIT", "2026-12-01T12:00:00+00:00"),
        _candidate("EF-NEW-EMPTY-AUDIT", "2026-12-01T11:00:00+00:00", audit_values={}),
        good,
    ]
    response = _call_latest(candidates, studies={item["id"]: item for item in candidates})
    assert response["study"] and response["study"]["id"] == "EF-OLD-AUDITED", f"rota devolveu {response['study'] and response['study']['id']}"
    assert response["audit_selection"] == {"required": True, "ignored_count": 2, "most_recent_ignored_id": "EF-NEW-NO-AUDIT"}


@pytest.mark.backend
def test_latest_never_returns_automobile_for_property_template():
    candidates = [
        _candidate("EF-AUTO", "2026-12-01T12:00:00+00:00", template_id="financial-study-itau-automovel-v1", audit_values={"x": {}}, asset="Automóvel"),
        _candidate("EF-IMOVEL", "2026-12-01T10:00:00+00:00", audit_values=_complete_audit()),
    ]
    response = _call_latest(candidates, studies={item["id"]: item for item in candidates})
    assert response["study"]["id"] == "EF-IMOVEL"


@pytest.mark.backend
def test_latest_distinguishes_error_from_empty():
    empty = _call_latest([])
    assert empty["success"] is True and empty["study"] is None
    assert empty["audit_selection"] == {"required": True, "ignored_count": 0, "most_recent_ignored_id": None}
    incomplete = _candidate("EF-1045122026-F71B597A07", "2026-12-01T12:00:00+00:00", audit_values={"quadro_resumo.prazo": {"display": "169 meses", "value": 169}})
    only_incomplete = _call_latest([incomplete], studies={incomplete["id"]: incomplete})
    assert only_incomplete["study"] is None
    assert only_incomplete["audit_selection"]["required"] is True
    assert only_incomplete["audit_selection"]["ignored_count"] >= 1
    assert only_incomplete["audit_selection"]["most_recent_ignored_id"] == "EF-1045122026-F71B597A07"
    error = _call_latest(list_error=RuntimeError("planilha indisponível"))
    assert getattr(error, "status_code", None) == 503

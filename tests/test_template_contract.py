from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
APP_JS = (ROOT / "backend" / "static" / "js" / "app.js").read_text(encoding="utf-8")
MAIN_PY = (ROOT / "backend" / "main.py").read_text(encoding="utf-8")


def test_template_identity_is_resolved_from_selected_groups():
    assert "function resolveStudyTemplateIdentity(items)" in APP_JS
    assert 'item.tipo_bem' in APP_JS
    assert 'financial-study-itau-imovel-v1' in APP_JS


def test_latest_audit_uses_filtered_backend_endpoint():
    assert '/financial-studies/latest?template_id=financial-study-itau-imovel-v1&status=Aprovado&require_audit=true' in APP_JS
    assert 'select_latest_snapshot_study' in MAIN_PY
    assert 'template_id: str' in MAIN_PY
    assert 'require_audit: bool' in MAIN_PY


def test_reserve_and_term_fallbacks_are_documented_in_code():
    assert 'function financialStudyReserveAnnualRate(item)' in APP_JS
    assert 'function financialStudyRemainingTerm(item' in APP_JS
    assert 'fundo_reserva_ano_source' in APP_JS


def test_rendered_audit_keys_cover_core_summary_and_quota_values():
    for key in (
        'quadro_resumo.carta_credito',
        'quadro_resumo.taxa_adm_ano',
        'quadro_resumo.fundo_reserva_ano',
        'quadro_resumo.cota.parcela_pos',
        'quadro_resumo.cota.saldo_devedor',
    ):
        assert key in APP_JS
    assert 'captureRenderedFinancialStudyAudit(target, items)' in APP_JS
    assert 'audit_values: auditValues' in APP_JS


def test_audit_cell_has_deterministic_id_numeric_value_and_display_contract():
    assert 'function auditCell(' in APP_JS
    assert 'function auditIdFor(' in APP_JS
    assert 'group, scenario, quotaIndex' in APP_JS
    assert 'data-audit-id' in APP_JS
    assert 'data-audit-value' in APP_JS
    assert 'data-audit-inputs' not in APP_JS
    assert 'data-audit-status' not in APP_JS


def test_audit_cell_uses_strict_display_contract():
    assert 'String(display ?? "").trim()' in APP_JS
    assert 'textContent' in APP_JS

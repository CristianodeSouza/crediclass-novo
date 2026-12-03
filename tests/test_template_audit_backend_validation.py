import copy

from backend.main import _validate_template_audit_snapshot


BASE_KEYS = [
    "carta_credito", "credito_liquido", "lance_embutido", "lance_manual",
    "lance_total", "parcela_inicial", "prazo_medio", "taxa_adm_ano",
    "taxa_adm_total", "taxa_adm_valor", "fundo_reserva_ano",
    "fundo_reserva_total", "prazo_sorteio_geral",
]


def valid_snapshot():
    entries = {}
    for index, key in enumerate(BASE_KEYS):
        status = "INFORMADO PELO OPERADOR" if key == "lance_manual" else "CALCULADO"
        entries[key] = {
            "key": f"quadro_resumo.{key}", "display": str(index + 1),
            "value": float(index + 1), "unit": "R$", "scope": "consolidado",
            "status": status, "inputs": [{"name": "fixture", "value": 1, "unit": "R$"}],
        }
    return {"template_id": "financial-study-itau-imovel-v1", "audit_values": entries}


def test_rejects_missing_required_key_with_422_contract():
    snapshot = valid_snapshot()
    snapshot["audit_values"].pop("quadro_resumo.carta_credito")
    errors = _validate_template_audit_snapshot(snapshot, "")
    assert any("chave obrigatória ausente" in error for error in errors)


def test_rejects_string_value():
    snapshot = valid_snapshot()
    snapshot["audit_values"]["quadro_resumo.carta_credito"]["value"] = "1"
    errors = _validate_template_audit_snapshot(snapshot, "")
    assert any("value deve ser numérico" in error for error in errors)


def test_rejects_empty_inputs_when_required():
    snapshot = valid_snapshot()
    snapshot["audit_values"]["quadro_resumo.carta_credito"]["inputs"] = []
    errors = _validate_template_audit_snapshot(snapshot, "")
    assert any("operandos ausentes" in error for error in errors)


def test_rejects_missing_and_duplicate_data_audit_id():
    snapshot = valid_snapshot()
    html = '<span data-audit-id="quadro_resumo.carta_credito">1</span><span data-audit-id="quadro_resumo.carta_credito">1</span>'
    errors = _validate_template_audit_snapshot(snapshot, html)
    assert any("duplicado" in error for error in errors)


def test_rejects_display_different_from_text_content():
    snapshot = valid_snapshot()
    html = '<span data-audit-id="quadro_resumo.carta_credito">999</span>'
    errors = _validate_template_audit_snapshot(snapshot, html)
    assert any("display diferente" in error for error in errors)

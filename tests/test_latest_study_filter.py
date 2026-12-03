import json
from pathlib import Path

from backend.financial_studies import has_complete_template_audit, select_latest_snapshot_study


def study(study_id, approved_at, status="Aprovado", admin="ITAÚ", asset_type="Imóvel"):
    return {
        "id": study_id,
        "approved_at": approved_at,
        "status": status,
        "snapshot": {"groups": [{"administrator": admin, "asset_type": asset_type}]},
    }


def test_selects_latest_matching_itau_property_study():
    result = select_latest_snapshot_study([
        study("old", "2026-01-01T10:00:00"),
        study("new", "2026-02-01T10:00:00"),
        study("car", "2026-03-01T10:00:00", asset_type="automovel"),
    ], administrator="itau", asset_type="imovel")
    assert result["id"] == "new"


def test_normalizes_accents_in_real_labels():
    result = select_latest_snapshot_study([study("real", "2026-04-01T10:00:00")], administrator="itau", asset_type="imovel")
    assert result["id"] == "real"


def test_does_not_classify_automobile_as_property():
    result = select_latest_snapshot_study([study("car", "2026-03-01T10:00:00", asset_type="automovel")], administrator="itau", asset_type="imovel")
    assert result is None


def test_requires_exclusive_administrator_match():
    mixed = study("mixed", "2026-03-01T10:00:00")
    mixed["snapshot"]["groups"].append({"administrator": "PORTO", "asset_type": "imovel"})
    assert select_latest_snapshot_study([mixed], administrator="itau", asset_type="imovel") is None


def test_ef1045_incomplete_audit_is_rejected_by_manifest():
    fixture = json.loads((Path(__file__).parent / "fixtures" / "itau_ef1045_incomplete.json").read_text(encoding="utf-8"))
    assert not has_complete_template_audit(fixture["snapshot"])
    assert select_latest_snapshot_study([fixture], administrator="itau", asset_type="imovel", require_audit=True) is None

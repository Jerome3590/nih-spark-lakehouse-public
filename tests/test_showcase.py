"""Automated validation tests for the Biomedical Literature & Lakehouse public repository."""

from __future__ import annotations

from pathlib import Path
import sys
import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from examples.resilient_client import (
    ContractValidationError,
    retry_with_backoff,
    validate_required_fields,
)
from examples.sandbox_demo import load_synthetic_response
from scripts.hygiene_scan import scan_repo


def test_synthetic_fixture_is_valid_and_marked_synthetic() -> None:
    resp = load_synthetic_response()
    assert resp["status"] == "ok"
    assert resp["synthetic"] is True
    assert resp["record_count"] == 4


def test_four_track_deterministic_provenance_contract() -> None:
    resp = load_synthetic_response()
    expected = {
        "variable_mapping",
        "cohort_sql_retrieval",
        "literature_bm25_discovery",
        "verbatim_passage_extraction",
    }
    assert set(resp["tracks_covered"]) == expected
    for rec in resp["sample_records"]:
        assert rec["deterministic_call"] is True
        prov = rec["provenance"]
        assert prov["excerpt_verified"] is True
        assert prov["char_end"] > prov["char_start"]


def test_openapi_contract_parses_cleanly() -> None:
    spec = yaml.safe_load((ROOT / "openapi.yaml").read_text(encoding="utf-8"))
    assert str(spec["openapi"]).startswith("3.")
    assert spec["info"]["title"]
    assert "/v1/retrieval/query" in spec["paths"]


def test_validate_required_fields_rejects_missing_keys() -> None:
    with pytest.raises(ContractValidationError):
        validate_required_fields({"schema_version": "1.0"}, ("schema_version", "records"))


def test_retry_with_backoff_recovers_after_transient_error() -> None:
    calls = {"n": 0}
    sleeps: list[float] = []

    @retry_with_backoff(max_attempts=3, base_delay_seconds=0.1, sleep_fn=sleeps.append)
    def flaky() -> str:
        calls["n"] += 1
        if calls["n"] < 3:
            raise ConnectionError("transient")
        return "recovered"

    assert flaky() == "recovered"
    assert calls["n"] == 3
    assert sleeps == [0.1, 0.2]


def test_hygiene_scan_reports_zero_findings() -> None:
    findings = scan_repo(ROOT)
    assert findings == [], f"Hygiene scan failed: {findings}"

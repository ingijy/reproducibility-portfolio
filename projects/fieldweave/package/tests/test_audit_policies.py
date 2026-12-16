from __future__ import annotations

import json
import subprocess
import sys

import pytest

from fieldweave.audit import audit_crosswalk, audit_csv

ROOT = __import__("pathlib").Path(__file__).parents[1]


def test_global_policy_flags_endpoint_reuse():
    rows = [
        {"question1_id": "A1", "question2_id": "B1"},
        {"question1_id": "B1", "question2_id": "C1"},
    ]
    issues = audit_crosswalk(rows, policy="global-one-to-one")
    assert [item["code"] for item in issues].count("endpoint_reused") == 1


def test_many_to_many_policy_allows_endpoint_reuse():
    rows = [
        {"question1_id": "A1", "question2_id": "B1"},
        {"question1_id": "B1", "question2_id": "C1"},
    ]
    issues = audit_crosswalk(rows, policy="many-to-many")
    assert not any(item["code"] == "endpoint_reused" for item in issues)


def test_pairwise_policy_allows_shared_instrument_across_distinct_pairs():
    rows = [
        {"question1_id": "A1", "question2_id": "B1", "question1_instrument_id": "A", "question2_instrument_id": "B"},
        {"question1_id": "B1", "question2_id": "C1", "question1_instrument_id": "B", "question2_instrument_id": "C"},
    ]
    issues = audit_crosswalk(rows, policy="per-instrument-pair")
    assert not any(item["code"] == "endpoint_reused" for item in issues)


def test_pairwise_policy_flags_reuse_within_same_instrument_pair():
    rows = [
        {"question1_id": "A1", "question2_id": "B1", "question1_instrument_id": "A", "question2_instrument_id": "B"},
        {"question1_id": "A1", "question2_id": "B2", "question1_instrument_id": "A", "question2_instrument_id": "B"},
    ]
    issues = audit_crosswalk(rows, policy="per-instrument-pair")
    assert any(item["code"] == "endpoint_reused" for item in issues)


def test_pairwise_policy_detects_duplicate_pair_even_if_orientation_reversed():
    rows = [
        {"question1_id": "A1", "question2_id": "B1", "question1_instrument_id": "A", "question2_instrument_id": "B"},
        {"question1_id": "B1", "question2_id": "A1", "question1_instrument_id": "B", "question2_instrument_id": "A"},
    ]
    issues = audit_crosswalk(rows, policy="per-instrument-pair")
    assert any(item["code"] == "duplicate_pair" for item in issues)
    assert any(item["code"] == "endpoint_reused" for item in issues)


def test_pairwise_policy_requires_instrument_columns():
    with pytest.raises(ValueError, match="question1_instrument_id"):
        audit_crosswalk([{"question1_id": "A", "question2_id": "B"}], policy="per-instrument-pair")


def test_partial_or_inconsistent_instrument_ids_are_reported():
    rows = [
        {"question1_id": "A1", "question2_id": "B1", "question1_instrument_id": "A", "question2_instrument_id": "B"},
        {"question1_id": "C1", "question2_id": "D1", "question1_instrument_id": "C", "question2_instrument_id": ""},
        {"question1_id": "E1", "question2_id": "F1", "question1_instrument_id": "", "question2_instrument_id": ""},
    ]
    codes = {item["code"] for item in audit_crosswalk(rows, policy="global-one-to-one")}
    assert "incomplete_instrument_identity" in codes
    assert "inconsistent_instrument_identity_scope" in codes


def test_audit_csv_writes_outputs_without_modifying_source(tmp_path):
    source = tmp_path / "crosswalk.csv"
    original = "question1_id,question2_id,match_score\nA1,B1,0.95\nB1,C1,0.90\n"
    source.write_text(original, encoding="utf-8")
    output = tmp_path / "audit"
    issues = audit_csv(source, output, policy="global-one-to-one")
    assert len(issues) == 1
    assert source.read_text(encoding="utf-8") == original
    payload = json.loads((output / "audit.json").read_text(encoding="utf-8"))
    assert payload["policy"] == "global-one-to-one"
    assert payload["issue_count"] == 1
    assert (output / "audit.csv").exists()


def test_cli_requires_explicit_policy(tmp_path):
    source = tmp_path / "input.csv"
    source.write_text("question1_id,question2_id\nA,B\n", encoding="utf-8")
    result = subprocess.run([sys.executable, "-m", "fieldweave.cli", "audit-crosswalk", str(source)],
                            capture_output=True, text=True, cwd=ROOT)
    assert result.returncode == 2
    assert "--policy" in result.stderr


def test_cli_returns_nonzero_for_error_and_writes_report(tmp_path):
    source = tmp_path / "input.csv"
    source.write_text("question1_id,question2_id\nA,B\nB,C\n", encoding="utf-8")
    output = tmp_path / "out"
    result = subprocess.run([sys.executable, "-m", "fieldweave.cli", "audit-crosswalk", str(source),
                             "--policy", "global-one-to-one", "--out", str(output)],
                            capture_output=True, text=True, cwd=ROOT)
    assert result.returncode == 1
    payload = json.loads((output / "audit.json").read_text(encoding="utf-8"))
    assert payload["issues"][0]["code"] == "endpoint_reused"


def test_empty_crosswalk_csv_with_pairwise_columns_is_valid(tmp_path):
    source = tmp_path / "empty.csv"
    source.write_text(
        "question1_id,question2_id,question1_instrument_id,question2_instrument_id\n",
        encoding="utf-8",
    )
    issues = audit_csv(source, tmp_path / "empty-audit", policy="per-instrument-pair")
    assert issues == []

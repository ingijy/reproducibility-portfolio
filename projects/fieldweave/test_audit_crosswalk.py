import importlib.util
from pathlib import Path

MODULE = Path(__file__).with_name("audit_crosswalk.py")
spec = importlib.util.spec_from_file_location("audit_crosswalk", MODULE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_global_policy_detects_endpoint_reuse():
    issues = module.audit([
        {"question1_id": "A", "question2_id": "B", "match_score": "0.95"},
        {"question1_id": "B", "question2_id": "C", "match_score": "0.90"},
    ], policy="global-one-to-one")
    assert sum(x["code"] == "endpoint_reused" for x in issues) == 1


def test_many_to_many_policy_allows_reuse():
    issues = module.audit([
        {"question1_id": "A", "question2_id": "B"},
        {"question1_id": "B", "question2_id": "C"},
    ], policy="many-to-many")
    assert not any(x["code"] == "endpoint_reused" for x in issues)


def test_per_instrument_pair_allows_same_variable_across_different_pairs():
    rows = [
        {"question1_id": "A1", "question2_id": "B1",
         "question1_instrument_id": "A", "question2_instrument_id": "B"},
        {"question1_id": "B1", "question2_id": "C1",
         "question1_instrument_id": "B", "question2_instrument_id": "C"},
    ]
    issues = module.audit(rows, policy="per-instrument-pair")
    assert not any(x["code"] == "endpoint_reused" for x in issues)


def test_per_instrument_pair_detects_reuse_within_same_pair():
    rows = [
        {"question1_id": "A1", "question2_id": "B1",
         "question1_instrument_id": "A", "question2_instrument_id": "B"},
        {"question1_id": "A1", "question2_id": "B2",
         "question1_instrument_id": "A", "question2_instrument_id": "B"},
    ]
    issues = module.audit(rows, policy="per-instrument-pair")
    assert any(x["code"] == "endpoint_reused" for x in issues)


def test_per_instrument_pair_requires_instrument_ids():
    try:
        module.audit([{"question1_id": "A", "question2_id": "B"}],
                     policy="per-instrument-pair")
    except ValueError as exc:
        assert "question1_instrument_id" in str(exc)
    else:
        raise AssertionError("missing instrument IDs must not silently weaken policy")


def test_duplicate_self_missing_and_invalid_score_are_reported():
    issues = module.audit([
        {"question1_id": "A", "question2_id": "B", "match_score": "nan"},
        {"question1_id": "B", "question2_id": "A", "match_score": "1.2"},
        {"question1_id": "C", "question2_id": "C"},
        {"question1_id": "", "question2_id": "D"},
    ], policy="global-one-to-one")
    codes = {x["code"] for x in issues}
    assert {"self_pair", "duplicate_pair", "invalid_score", "missing_endpoint"} <= codes


def test_per_instrument_pair_rejects_reuse_within_same_directional_pair():
    rows = [
        {"question1_id": "A1", "question2_id": "B1",
         "question1_instrument_id": "A", "question2_instrument_id": "B"},
        {"question1_id": "A2", "question2_id": "B1",
         "question1_instrument_id": "A", "question2_instrument_id": "B"},
    ]
    issues = module.audit(rows, policy="per-instrument-pair")
    assert any(x["code"] == "endpoint_reused" for x in issues)


def test_same_question_number_in_different_instruments_is_not_a_self_pair():
    issues = module.audit([
        {"question1_id": "1", "question2_id": "1",
         "question1_instrument_id": "instrument-A", "question2_instrument_id": "instrument-B"}
    ], policy="global-one-to-one")
    assert not any(x["code"] == "self_pair" for x in issues)


def test_same_question_number_in_different_instruments_are_distinct_endpoints():
    issues = module.audit([
        {"question1_id": "1", "question2_id": "2",
         "question1_instrument_id": "instrument-A", "question2_instrument_id": "instrument-B"},
        {"question1_id": "1", "question2_id": "3",
         "question1_instrument_id": "instrument-C", "question2_instrument_id": "instrument-D"},
    ], policy="global-one-to-one")
    assert not any(x["code"] == "endpoint_reused" for x in issues)


def test_audit_requires_explicit_policy():
    try:
        module.audit([{"question1_id": "A", "question2_id": "B"}])
    except TypeError:
        pass
    else:
        raise AssertionError("audit must not silently assume a cardinality policy")


def test_per_instrument_pair_duplicate_is_detected_when_row_orientation_reverses():
    rows = [
        {"question1_id": "A1", "question2_id": "B1",
         "question1_instrument_id": "A", "question2_instrument_id": "B"},
        {"question1_id": "B1", "question2_id": "A1",
         "question1_instrument_id": "B", "question2_instrument_id": "A"},
    ]
    issues = module.audit(rows, policy="per-instrument-pair")
    assert any(x["code"] == "duplicate_pair" for x in issues)
    assert any(x["code"] == "endpoint_reused" for x in issues)


def test_partial_instrument_identity_is_never_silently_accepted():
    rows = [
        {"question1_id": "A1", "question2_id": "B1",
         "question1_instrument_id": "A", "question2_instrument_id": ""}
    ]
    issues = module.audit(rows, policy="global-one-to-one")
    assert any(x["code"] == "incomplete_instrument_identity" for x in issues)


def test_instrument_identity_scope_must_be_consistent_across_file():
    rows = [
        {"question1_id": "A1", "question2_id": "B1",
         "question1_instrument_id": "A", "question2_instrument_id": "B"},
        {"question1_id": "C1", "question2_id": "D1",
         "question1_instrument_id": "", "question2_instrument_id": ""},
    ]
    issues = module.audit(rows, policy="global-one-to-one")
    assert any(x["code"] == "inconsistent_instrument_identity_scope" for x in issues)


def test_cli_requires_explicit_policy(tmp_path):
    import subprocess
    import sys
    source = tmp_path / "input.csv"
    source.write_text("question1_id,question2_id\nA,B\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(MODULE), str(source)],
        capture_output=True, text=True
    )
    assert result.returncode == 2
    assert "--policy" in result.stderr


def test_cli_writes_audit_without_mutating_source(tmp_path):
    import json
    import subprocess
    import sys
    source = tmp_path / "input.csv"
    original = "question1_id,question2_id,match_score\nA,B,0.9\nB,C,0.8\n"
    source.write_text(original, encoding="utf-8")
    out = tmp_path / "out"
    result = subprocess.run(
        [sys.executable, str(MODULE), str(source), "--policy", "global-one-to-one", "--out", str(out)],
        capture_output=True, text=True
    )
    assert result.returncode == 1
    assert source.read_text(encoding="utf-8") == original
    payload = json.loads((out / "audit.json").read_text(encoding="utf-8"))
    assert payload["policy"] == "global-one-to-one"
    assert payload["issue_count"] == 1
    assert payload["issues"][0]["code"] == "endpoint_reused"
    assert (out / "audit.csv").exists()

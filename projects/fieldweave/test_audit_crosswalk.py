import importlib.util
from pathlib import Path

MODULE = Path(__file__).with_name("audit_crosswalk.py")
spec = importlib.util.spec_from_file_location("audit_crosswalk", MODULE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_strict_one_to_one_detects_endpoint_reuse():
    issues = module.audit([
        {"question1_id": "A", "question2_id": "B", "match_score": "0.95"},
        {"question1_id": "B", "question2_id": "C", "match_score": "0.90"},
    ])
    assert sum(x["code"] == "endpoint_reused" for x in issues) == 1


def test_many_to_many_mode_allows_reuse():
    issues = module.audit([
        {"question1_id": "A", "question2_id": "B"},
        {"question1_id": "B", "question2_id": "C"},
    ], strict=False)
    assert not any(x["code"] == "endpoint_reused" for x in issues)


def test_duplicate_self_missing_and_invalid_score_are_reported():
    issues = module.audit([
        {"question1_id": "A", "question2_id": "B", "match_score": "nan"},
        {"question1_id": "B", "question2_id": "A", "match_score": "1.2"},
        {"question1_id": "C", "question2_id": "C"},
        {"question1_id": "", "question2_id": "D"},
    ])
    codes = {x["code"] for x in issues}
    assert {"self_pair", "duplicate_pair", "invalid_score", "missing_endpoint"} <= codes

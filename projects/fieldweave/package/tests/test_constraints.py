from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from fieldweave.constraints import audit_observations_csv, audit_subset_constraints

ROOT = Path(__file__).parents[1]
RULES = [{
    "type": "subset",
    "subset_metric": "PM-9",
    "superset_metric": "PM-8",
    "source": {
        "publisher": "CDC",
        "document": "PS23-0011 Performance Measures Guidance v2.0",
        "page": 9,
        "url": "https://www.reginfo.gov/public/do/DownloadDocument?objectID=159669401",
        "note": "PM-9 is a subset of PM-8 and cannot exceed PM-8.",
    },
}]


def obs(metric, value, period="2026-Q1", group="all", unit="people"):
    return {"metric_id": metric, "period": period, "group_key": group, "value": str(value), "unit": unit}


def test_cdc_pm9_subset_invariant_passes_when_aligned():
    rows = [obs("PM-8", 100), obs("PM-9", 60)]
    assert audit_subset_constraints(rows, RULES) == []


def test_cdc_pm9_subset_invariant_detects_excess():
    rows = [obs("PM-8", 100), obs("PM-9", 101)]
    issues = audit_subset_constraints(rows, RULES)
    assert len(issues) == 1
    assert issues[0]["code"] == "subset_exceeds_superset"
    assert issues[0]["severity"] == "error"


def test_subset_comparison_is_exact_decimal_not_binary_float():
    rows = [obs("PM-8", "0.3"), obs("PM-9", "0.3000000000000000000001")]
    issues = audit_subset_constraints(rows, RULES)
    assert any(issue["code"] == "subset_exceeds_superset" for issue in issues)


def test_group_and_period_must_match_before_comparison():
    rows = [
        obs("PM-8", 100, period="2026-Q1", group="age=18-24"),
        obs("PM-9", 120, period="2026-Q1", group="age=25-34"),
        obs("PM-8", 100, period="2026-Q2", group="all"),
        obs("PM-9", 120, period="2026-Q3", group="all"),
    ]
    issues = audit_subset_constraints(rows, RULES)
    assert not any(issue["code"] == "subset_exceeds_superset" for issue in issues)
    assert any(issue["code"] == "missing_superset_observation" for issue in issues)
    assert any(issue["code"] == "missing_subset_observation" for issue in issues)


def test_unit_mismatch_is_an_error_not_a_numeric_comparison():
    rows = [obs("PM-8", 100, unit="people"), obs("PM-9", 60, unit="visits")]
    issues = audit_subset_constraints(rows, RULES)
    assert len(issues) == 1
    assert issues[0]["code"] == "subset_unit_mismatch"


def test_duplicate_metric_period_group_is_rejected():
    rows = [obs("PM-8", 100), obs("PM-8", 101), obs("PM-9", 60)]
    issues = audit_subset_constraints(rows, RULES)
    assert any(issue["code"] == "duplicate_observation" for issue in issues)


def test_negative_nonfinite_and_non_numeric_values_are_rejected():
    rows = [
        obs("PM-8", -1),
        obs("PM-8", "NaN", period="2026-Q2"),
        obs("PM-8", "Inf", period="2026-Q3"),
        obs("PM-8", "unknown", period="2026-Q4"),
    ]
    issues = audit_subset_constraints(rows, RULES)
    assert len([issue for issue in issues if issue["code"] == "invalid_observation_value"]) == 4


def test_missing_counterpart_is_warning_not_assumed_zero():
    rows = [obs("PM-9", 5)]
    issues = audit_subset_constraints(rows, RULES)
    assert len(issues) == 1
    assert issues[0]["code"] == "missing_superset_observation"
    assert issues[0]["severity"] == "warning"


def test_empty_rule_set_fails_closed():
    import pytest
    with pytest.raises(ValueError, match="At least one subset rule"):
        audit_subset_constraints([], [], columns={
            "metric_id", "period", "group_key", "value", "unit"
        })


def test_direct_api_rejects_non_object_rules():
    import pytest
    with pytest.raises(ValueError, match="Every rule"):
        audit_subset_constraints([], ["not-a-rule"], columns={
            "metric_id", "period", "group_key", "value", "unit"
        })


def test_rule_with_no_observations_fails_closed():
    issues = audit_subset_constraints([], RULES, columns={
        "metric_id", "period", "group_key", "value", "unit"
    })
    assert len(issues) == 1
    assert issues[0]["code"] == "rule_metrics_not_observed"
    assert issues[0]["severity"] == "error"


def test_cli_writes_audit_and_preserves_input(tmp_path):
    source = tmp_path / "observations.csv"
    original = "metric_id,period,group_key,value,unit\\nPM-8,2026-Q1,all,100,people\\nPM-9,2026-Q1,all,120,people\\n"
    source.write_text(original, encoding="utf-8")
    rules_path = tmp_path / "rules.json"
    rules_path.write_text(json.dumps({"rules": RULES}), encoding="utf-8")
    output = tmp_path / "audit"
    result = subprocess.run(
        [sys.executable, "-m", "fieldweave.cli", "audit-values", str(source),
         "--rules", str(rules_path), "--out", str(output)],
        capture_output=True, text=True, cwd=ROOT,
    )
    assert result.returncode == 1
    assert source.read_text(encoding="utf-8") == original
    payload = json.loads((output / "audit.json").read_text(encoding="utf-8"))
    assert payload["error_count"] == 1
    assert payload["issues"][0]["code"] == "subset_exceeds_superset"
    assert (output / "audit.csv").exists()


def test_rules_document_must_be_an_object(tmp_path):
    source = tmp_path / "observations.csv"
    source.write_text(
        "metric_id,period,group_key,value,unit\\nPM-8,2026-Q1,all,100,people\\n",
        encoding="utf-8",
    )
    rules_path = tmp_path / "rules.json"
    rules_path.write_text("[]", encoding="utf-8")
    import pytest
    with pytest.raises(ValueError, match="JSON object"):
        audit_observations_csv(source, rules_path, tmp_path / "out")


def test_each_rule_must_be_an_object(tmp_path):
    source = tmp_path / "observations.csv"
    source.write_text(
        "metric_id,period,group_key,value,unit\\nPM-8,2026-Q1,all,100,people\\n",
        encoding="utf-8",
    )
    rules_path = tmp_path / "rules.json"
    rules_path.write_text('{"rules": ["not-a-rule"]}', encoding="utf-8")
    import pytest
    with pytest.raises(ValueError, match="item in the rules array"):
        audit_observations_csv(source, rules_path, tmp_path / "out")


def test_csv_audit_uses_source_rule_provenance(tmp_path):
    source = tmp_path / "observations.csv"
    source.write_text(
        "metric_id,period,group_key,value,unit\\nPM-8,2026-Q1,all,100,people\\nPM-9,2026-Q1,all,60,people\\n",
        encoding="utf-8",
    )
    rules_path = tmp_path / "rules.json"
    rules_path.write_text(json.dumps({"rules": RULES}), encoding="utf-8")
    issues = audit_observations_csv(source, rules_path, tmp_path / "out")
    assert issues == []
    payload = json.loads((tmp_path / "out" / "audit.json").read_text(encoding="utf-8"))
    assert payload["rules"][0]["source"]["page"] == 9


def test_duplicate_required_csv_headers_are_rejected(tmp_path):
    import pytest
    source = tmp_path / "observations.csv"
    source.write_text(
        "metric_id,period,group_key,value,value,unit\\nPM-8,2026-Q1,all,100,999,people\\n",
        encoding="utf-8",
    )
    rules_path = tmp_path / "rules.json"
    rules_path.write_text(json.dumps({"rules": RULES}), encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate column names.*'value'"):
        audit_observations_csv(source, rules_path, tmp_path / "out")


def test_duplicate_optional_csv_headers_are_also_rejected(tmp_path):
    import pytest
    source = tmp_path / "observations.csv"
    source.write_text(
        "metric_id,period,group_key,value,unit,notes,notes\\nPM-8,2026-Q1,all,100,people,a,b\\n",
        encoding="utf-8",
    )
    rules_path = tmp_path / "rules.json"
    rules_path.write_text(json.dumps({"rules": RULES}), encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate column names.*'notes'"):
        audit_observations_csv(source, rules_path, tmp_path / "out")


def test_csv_rows_with_extra_fields_are_rejected(tmp_path):
    import pytest
    source = tmp_path / "observations.csv"
    source.write_text(
        "metric_id,period,group_key,value,unit\\nPM-8,2026-Q1,all,100,people,unexpected\\n",
        encoding="utf-8",
    )
    rules_path = tmp_path / "rules.json"
    rules_path.write_text(json.dumps({"rules": RULES}), encoding="utf-8")
    with pytest.raises(ValueError, match="row 2 contains 1 extra field"):
        audit_observations_csv(source, rules_path, tmp_path / "out")


def test_csv_rows_with_missing_fields_are_rejected_instead_of_defaulting_group(tmp_path):
    import pytest
    source = tmp_path / "observations.csv"
    # group_key is the final column here. A truncated row must not be silently
    # interpreted as the aggregate "all" group by the API's blank-group rule.
    source.write_text(
        "metric_id,period,value,unit,group_key\\nPM-8,2026-Q1,100,people\\n",
        encoding="utf-8",
    )
    rules_path = tmp_path / "rules.json"
    rules_path.write_text(json.dumps({"rules": RULES}), encoding="utf-8")
    with pytest.raises(ValueError, match="row 2 has fewer fields"):
        audit_observations_csv(source, rules_path, tmp_path / "out")


def test_duplicate_top_level_rules_json_keys_are_rejected(tmp_path):
    import pytest
    source = tmp_path / "observations.csv"
    source.write_text(
        "metric_id,period,group_key,value,unit\\nPM-8,2026-Q1,all,100,people\\nPM-9,2026-Q1,all,60,people\\n",
        encoding="utf-8",
    )
    rules_path = tmp_path / "rules.json"
    rules_path.write_text('{"rules": [], "rules": ' + json.dumps(RULES) + '}', encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate object key 'rules'"):
        audit_observations_csv(source, rules_path, tmp_path / "out")


def test_duplicate_nested_subset_metric_json_keys_are_rejected(tmp_path):
    import pytest
    source = tmp_path / "observations.csv"
    source.write_text(
        "metric_id,period,group_key,value,unit\\nPM-8,2026-Q1,all,100,people\\nPM-9,2026-Q1,all,60,people\\n",
        encoding="utf-8",
    )
    rules_path = tmp_path / "rules.json"
    rules_path.write_text(
        '{"rules": [{"type": "subset", "subset_metric": "PM-9", '
        '"subset_metric": "PM-10", "superset_metric": "PM-8"}]}',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicate object key 'subset_metric'"):
        audit_observations_csv(source, rules_path, tmp_path / "out")

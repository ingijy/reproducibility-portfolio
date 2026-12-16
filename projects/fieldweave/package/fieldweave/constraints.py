from __future__ import annotations

import csv
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable

OBSERVATION_COLUMNS = ("metric_id", "period", "group_key", "value", "unit")


def _text(value: object) -> str:
    return str(value if value is not None else "").strip()


def _decimal(value: object) -> Decimal | None:
    try:
        result = Decimal(_text(value))
    except (InvalidOperation, ValueError):
        return None
    return result if result.is_finite() else None


def audit_subset_constraints(
    observations: Iterable[dict],
    rules: list[dict],
    columns: Iterable[str] | None = None,
) -> list[dict]:
    """Check explicit subset constraints for aligned reporting observations.

    Rows are compared only when metric ID, reporting period, and group_key match.
    Missing counterparts are warnings, not assumed zeros. Values are parsed as
    Decimal to avoid binary floating-point boundary errors. The input is never
    changed.
    """
    if not isinstance(rules, list):
        raise ValueError("Rules must be a list.")
    if any(not isinstance(rule, dict) for rule in rules):
        raise ValueError("Every rule must be an object.")
    if not rules:
        raise ValueError("At least one subset rule is required; refusing to run an empty audit.")

    rows = list(observations)
    available_columns = set(columns) if columns is not None else (set(rows[0]) if rows else set())
    missing = set(OBSERVATION_COLUMNS) - available_columns
    if missing:
        raise ValueError("Missing observation columns: " + ", ".join(sorted(missing)))

    issues: list[dict] = []
    indexed: dict[tuple[str, str, str], dict] = {}

    for row_number, row in enumerate(rows, 2):
        metric = _text(row.get("metric_id"))
        period = _text(row.get("period"))
        group = _text(row.get("group_key")) or "all"
        unit = _text(row.get("unit"))
        raw_value = row.get("value")
        key = (metric, period, group)

        if not metric or not period or not unit:
            issues.append({
                "row": row_number, "severity": "error", "code": "missing_observation_identity",
                "metric_id": metric, "period": period, "group_key": group,
                "details": "metric_id, period, and unit are required.",
            })
            continue

        if key in indexed:
            issues.append({
                "row": row_number, "severity": "error", "code": "duplicate_observation",
                "metric_id": metric, "period": period, "group_key": group,
                "details": f"Same metric/period/group already appears on row {indexed[key]['row']}.",
            })
            continue

        value = _decimal(raw_value)
        if value is None or value < 0:
            issues.append({
                "row": row_number, "severity": "error", "code": "invalid_observation_value",
                "metric_id": metric, "period": period, "group_key": group,
                "details": f"Expected a finite non-negative numeric value, got {_text(raw_value)!r}.",
            })
            continue

        indexed[key] = {
            "row": row_number, "metric_id": metric, "period": period,
            "group_key": group, "unit": unit, "value": value,
        }

    for rule_index, rule in enumerate(rules, 1):
        if rule.get("type") != "subset":
            issues.append({
                "row": None, "severity": "error", "code": "unsupported_constraint_type",
                "metric_id": "", "period": "", "group_key": "",
                "details": f"Rule {rule_index} has unsupported type {rule.get('type')!r}.",
            })
            continue

        subset_metric = _text(rule.get("subset_metric"))
        superset_metric = _text(rule.get("superset_metric"))
        if not subset_metric or not superset_metric or subset_metric == superset_metric:
            issues.append({
                "row": None, "severity": "error", "code": "invalid_subset_rule",
                "metric_id": subset_metric, "period": "", "group_key": "",
                "details": f"Rule {rule_index} must name distinct subset_metric and superset_metric IDs.",
            })
            continue

        subset_rows = {
            (obs["period"], obs["group_key"]): obs
            for key, obs in indexed.items() if key[0] == subset_metric
        }
        superset_rows = {
            (obs["period"], obs["group_key"]): obs
            for key, obs in indexed.items() if key[0] == superset_metric
        }

        if not subset_rows and not superset_rows:
            issues.append({
                "row": None, "severity": "error", "code": "rule_metrics_not_observed",
                "metric_id": subset_metric, "period": "", "group_key": "",
                "details": (
                    f"Neither {subset_metric} nor {superset_metric} has a valid observation; "
                    "the subset rule could not be evaluated."
                ),
            })
            continue

        for (period, group), subset_obs in subset_rows.items():
            superset_obs = superset_rows.get((period, group))
            if superset_obs is None:
                issues.append({
                    "row": subset_obs["row"], "severity": "warning", "code": "missing_superset_observation",
                    "metric_id": subset_metric, "period": period, "group_key": group,
                    "details": f"No aligned {superset_metric} observation for this period and group; no zero was assumed.",
                })
                continue
            if subset_obs["unit"] != superset_obs["unit"]:
                issues.append({
                    "row": subset_obs["row"], "severity": "error", "code": "subset_unit_mismatch",
                    "metric_id": subset_metric, "period": period, "group_key": group,
                    "details": f"{subset_metric} unit {subset_obs['unit']!r} differs from {superset_metric} unit {superset_obs['unit']!r}.",
                })
                continue
            if subset_obs["value"] > superset_obs["value"]:
                issues.append({
                    "row": subset_obs["row"], "severity": "error", "code": "subset_exceeds_superset",
                    "metric_id": subset_metric, "period": period, "group_key": group,
                    "details": (f"{subset_metric}={subset_obs['value']} {subset_obs['unit']} exceeds "
                                f"{superset_metric}={superset_obs['value']} {superset_obs['unit']}."),
                })

        for (period, group), superset_obs in superset_rows.items():
            if (period, group) not in subset_rows:
                issues.append({
                    "row": superset_obs["row"], "severity": "warning", "code": "missing_subset_observation",
                    "metric_id": subset_metric, "period": period, "group_key": group,
                    "details": f"No aligned {subset_metric} observation for this period and group; absence was not treated as zero.",
                })

    return issues


def audit_observations_csv(
    input_path: str | Path,
    rules_path: str | Path,
    output_dir: str | Path,
) -> list[dict]:
    source = Path(input_path)
    with source.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        fieldnames = reader.fieldnames or []
        if len(fieldnames) != len(set(fieldnames)):
            duplicates = sorted({name for name in fieldnames if fieldnames.count(name) > 1})
            raise ValueError(
                "Observation CSV contains duplicate column names: " + ", ".join(repr(name) for name in duplicates)
            )
        missing = set(OBSERVATION_COLUMNS) - set(fieldnames)
        if missing:
            raise ValueError("Missing observation columns: " + ", ".join(sorted(missing)))
        rows = []
        for row_number, row in enumerate(reader, 2):
            if None in row:
                extra_count = len(row[None])
                raise ValueError(
                    f"Observation CSV row {row_number} contains {extra_count} extra field(s) beyond the header."
                )
            if any(value is None for value in row.values()):
                raise ValueError(
                    f"Observation CSV row {row_number} has fewer fields than the header."
                )
            rows.append(row)

    rules_document = json.loads(\n        Path(rules_path).read_text(encoding="utf-8"), object_pairs_hook=_unique_json_object\n    )
    if not isinstance(rules_document, dict):
        raise ValueError("Rules file must contain a JSON object.")
    rules = rules_document.get("rules")
    if not isinstance(rules, list):
        raise ValueError("Rules file must contain a 'rules' array.")
    if any(not isinstance(rule, dict) for rule in rules):
        raise ValueError("Every item in the rules array must be a JSON object.")

    issues = audit_subset_constraints(rows, rules, columns=fieldnames)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    payload = {
        "input": source.name,
        "rules_file": Path(rules_path).name,
        "row_count": len(rows),
        "rule_count": len(rules),
        "issue_count": len(issues),
        "error_count": sum(item["severity"] == "error" for item in issues),
        "warning_count": sum(item["severity"] == "warning" for item in issues),
        "rules": rules,
        "issues": issues,
    }
    (out / "audit.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    with (out / "audit.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        columns = ["row", "severity", "code", "metric_id", "period", "group_key", "details"]
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(issues)
    return issues

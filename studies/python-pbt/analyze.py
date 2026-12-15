"""Fixed public-data PBT reanalysis; AI-assisted implementation.

This does not rerun the original mutation experiments or certify a reviewer.
Only Python's standard library is used. See PROTOCOL.md and ATTRIBUTION.md.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import platform
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_INPUT = ROOT / "data" / "param_sweep_times_df.csv"
SOURCE_COMMIT = "29ef46af8d3a966118bf33890da9468c31422fa2"
SOURCE_PATH = "mutation-testing/data/param_sweep_times_df.csv"
EXPECTED_SHA256 = "466d767afe98e0addfcfd1c63f9273d624ddc6fbdb08fb6215080ba98ad8cea4"
EXPECTED_BLOB_SHA1 = "30fe6baa88cc05b1fae17b6648cf4fd6df1fbc34"
THRESHOLDS = (0, 1, 5, 10, 20, 30, 40, 50, 100, 150, 200, 250, 300, 350, 400, 450, 500)
PAPER_PERCENTAGES = {1: 55, 20: 76, 100: 86, 350: 96}
REQUIRED_FIELDS = ("filename", "mutation", "status", "foundidx")
MISSING_INDICES = frozenset(("", "None"))


class DataValidationError(ValueError):
    """The fixed study rules do not permit this input."""


def _integer(text: str, label: str) -> int:
    try:
        value = Decimal(text)
    except InvalidOperation as error:
        raise DataValidationError(f"{label}: expected an integer, got {text!r}") from error
    if not value.is_finite() or value != value.to_integral_value():
        raise DataValidationError(f"{label}: expected a finite integer, got {text!r}")
    return int(value)


def discovery_index(text: str, label: str) -> int | None:
    text = text.strip()
    if text in MISSING_INDICES:
        return None
    index = _integer(text, label)
    if not 0 <= index < 500:
        raise DataValidationError(f"{label}: index {index} is outside 0..499")
    return index


def read_rows(payload: bytes) -> list[dict[str, str]]:
    try:
        content = payload.decode("utf-8")
    except UnicodeDecodeError as error:
        raise DataValidationError("Input is not UTF-8") from error
    reader = csv.DictReader(io.StringIO(content, newline=""))
    headers = reader.fieldnames or []
    if len(headers) != len(set(headers)):
        raise DataValidationError("CSV has duplicate header names")
    absent = set(REQUIRED_FIELDS) - set(headers)
    if absent:
        raise DataValidationError(f"CSV is missing required columns: {sorted(absent)}")
    rows = []
    for line, row in enumerate(reader, start=2):
        if None in row or any(value is None for value in row.values()):
            raise DataValidationError(f"CSV row {line} has a different field count")
        rows.append(row)
    return rows


def aggregate_rows(rows: list[dict[str, str]]) -> dict:
    earliest = {}
    counts = Counter({"rows": 0, "killed_rows": 0, "killed_rows_missing_index": 0,
                      "qualifying_killed_rows": 0, "non_killed_rows_with_index": 0})
    statuses = Counter()
    per_project = {}
    for line, row in enumerate(rows, start=2):
        for field in REQUIRED_FIELDS:
            if field not in row or not isinstance(row[field], str):
                raise DataValidationError(f"Row {line}: missing string field {field!r}")
        project = row["filename"]
        if not project.strip():
            raise DataValidationError(f"Row {line}: empty project label")
        mutation = _integer(row["mutation"].strip(), f"Row {line} mutation")
        if mutation < 0:
            raise DataValidationError(f"Row {line}: negative mutation ID")
        status = row["status"]
        if status not in {"Killed", "Survived"}:
            raise DataValidationError(f"Row {line}: unexpected status {status!r}")
        index = discovery_index(row["foundidx"], f"Row {line} foundidx")
        pc = per_project.setdefault(project, Counter({"rows": 0, "killed_rows": 0,
            "killed_rows_missing_index": 0, "qualifying_killed_rows": 0}))
        counts["rows"] += 1
        pc["rows"] += 1
        statuses[status] += 1
        if status != "Killed":
            counts["non_killed_rows_with_index"] += int(index is not None)
            continue
        counts["killed_rows"] += 1
        pc["killed_rows"] += 1
        if index is None:
            counts["killed_rows_missing_index"] += 1
            pc["killed_rows_missing_index"] += 1
            continue
        counts["qualifying_killed_rows"] += 1
        pc["qualifying_killed_rows"] += 1
        one_based = index + 1
        key = (project, mutation)
        earliest[key] = min(earliest.get(key, one_based), one_based)
    return {"earliest": earliest, "row_counts": dict(counts),
            "status_counts": dict(statuses), "project_row_counts": per_project}


def _fraction(value: Fraction) -> dict:
    return {"numerator": value.numerator, "denominator": value.denominator,
            "percent": float(100 * value)}


def _rounded_percent(numerator: int, denominator: int) -> int:
    quotient, remainder = divmod(100 * numerator, denominator)
    return quotient + int(2 * remainder >= denominator)


def threshold_set_check(rows: list[dict[str, str]]) -> dict[int, int]:
    """Different aggregation: union qualified keys directly at each cutoff."""
    sets = {threshold: set() for threshold in THRESHOLDS}
    for row in rows:
        if row["status"] != "Killed" or row["foundidx"].strip() in MISSING_INDICES:
            continue
        # Schema and numeric domain have already been checked.
        index = int(Decimal(row["foundidx"].strip()))
        key = (row["filename"], int(Decimal(row["mutation"].strip())))
        for threshold in THRESHOLDS:
            if index < threshold:
                sets[threshold].add(key)
    for low, high in zip(THRESHOLDS, THRESHOLDS[1:]):
        if not sets[low] <= sets[high]:
            raise DataValidationError("Non-nested threshold sets")
    return {threshold: len(values) for threshold, values in sets.items()}


def summarize(rows: list[dict[str, str]]) -> dict:
    collected = aggregate_rows(rows)
    earliest = collected.pop("earliest")
    project_rows = collected.pop("project_row_counts")
    denominator = len(earliest)
    if denominator == 0:
        raise DataValidationError("No qualifying discoveries; conditional fractions undefined")
    curve = []
    for threshold in THRESHOLDS:
        found = sum(first <= threshold for first in earliest.values())
        point = {"input_limit": threshold, "mutations_found": found,
                 "denominator": denominator, "percent": 100 * found / denominator,
                 "rounded_percent": _rounded_percent(found, denominator)}
        if threshold in PAPER_PERCENTAGES:
            point["paper_rounded_percent"] = PAPER_PERCENTAGES[threshold]
            point["matches_paper"] = point["rounded_percent"] == PAPER_PERCENTAGES[threshold]
        curve.append(point)
    second_counts = threshold_set_check(rows)
    if second_counts != {p["input_limit"]: p["mutations_found"] for p in curve}:
        raise DataValidationError("Aggregation strategies disagree")
    project_denominators = Counter()
    project_found20 = Counter()
    for (project, _), first in earliest.items():
        project_denominators[project] += 1
        project_found20[project] += int(first <= 20)
    projects = []
    for project in sorted(project_rows):
        d, n = project_denominators[project], project_found20[project]
        projects.append({"project": project, **dict(project_rows[project]),
                         "discovered_within_500": d, "discovered_within_20": n,
                         "discovered_after_20": d - n,
                         "fraction_20": _fraction(Fraction(n, d)) if d else None,
                         "conditional_fraction_defined": bool(d)})
    eligible = [p for p in projects if p["conditional_fraction_defined"]]
    excluded = [p["project"] for p in projects if not p["conditional_fraction_defined"]]
    total_found20 = sum(p["discovered_within_20"] for p in eligible)
    pooled = Fraction(total_found20, denominator)
    fractions = [Fraction(p["discovered_within_20"], p["discovered_within_500"]) for p in eligible]
    macro = sum(fractions, Fraction()) / len(eligible)
    weighted = sum((f * p["discovered_within_500"] for f, p in zip(fractions, eligible)), Fraction()) / denominator
    if weighted != pooled or sum(p["discovered_within_500"] for p in eligible) != denominator:
        raise DataValidationError("Project totals do not recover pooled fraction")
    leave_one_out = []
    for p in eligible:
        n = total_found20 - p["discovered_within_20"]
        d = denominator - p["discovered_within_500"]
        f = Fraction(n, d) if d else None
        leave_one_out.append({"omitted_project": p["project"],
            "remaining_found20": n, "remaining_discovered500": d,
            "fraction_20": _fraction(f) if f is not None else None,
            "change_percentage_points": float(100 * (f - pooled)) if f is not None else None})
    valid_loo = [p for p in leave_one_out if p["fraction_20"] is not None]
    key = lambda p: Fraction(p["remaining_found20"], p["remaining_discovered500"])
    loo_range = {"minimum": min(valid_loo, key=key), "maximum": max(valid_loo, key=key)} if valid_loo else None
    lo, hi = min(fractions), max(fractions)
    return {
        **collected, "denominator": denominator,
        "denominator_definition": "Distinct (project, mutation) keys with Killed status and a valid index within 500 inputs",
        "curve": curve,
        "four_paper_percentages_match": all(p["matches_paper"] for p in curve if "matches_paper" in p),
        "project_count_in_csv": len(projects), "eligible_project_count": len(eligible),
        "projects_with_undefined_conditional_fraction": excluded,
        "pooled_fraction_20": _fraction(pooled),
        "equal_project_mean_fraction_20": _fraction(macro),
        "macro_minus_pooled_percentage_points": float(100 * (macro - pooled)),
        "project_fraction_range": {
            "minimum": {**_fraction(lo), "projects": [p["project"] for p, f in zip(eligible, fractions) if f == lo]},
            "maximum": {**_fraction(hi), "projects": [p["project"] for p, f in zip(eligible, fractions) if f == hi]}},
        "projects": projects, "leave_one_project_out": leave_one_out,
        "leave_one_project_out_range": loo_range,
        "cross_checks": {"threshold_sets_agree": True,
            "set_counts": {str(k): v for k, v in second_counts.items()},
            "project_totals_and_weighted_mean_agree": True,
            "scope": "Internal checks on the same released data, not external independent reproduction"}
    }


def _csv_content(fieldnames: list[str], rows: list[dict]) -> str:
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def run_analysis(input_path: Path, output_dir: Path, operator: str = "unspecified") -> dict:
    if output_dir.exists():
        raise FileExistsError(f"Output directory already exists: {output_dir}")
    started = time.perf_counter()
    payload = input_path.read_bytes()
    sha256 = hashlib.sha256(payload).hexdigest()
    blob_sha1 = hashlib.sha1(b"blob " + str(len(payload)).encode("ascii") + b"\0" + payload).hexdigest()
    if sha256 != EXPECTED_SHA256 or blob_sha1 != EXPECTED_BLOB_SHA1:
        raise DataValidationError("Input identity mismatch; accepts only the pinned public CSV")
    analysis = summarize(read_rows(payload))
    tool_sha256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result = {
        "schema_version": 1,
        "scope": "Exploratory descriptive reanalysis of saved author measurements; original mutation experiments not rerun",
        "source": {"repository": "https://github.com/ucsd-salad/python-pbt-eval",
                   "commit": SOURCE_COMMIT, "path": SOURCE_PATH, "bytes": len(payload),
                   "sha256": sha256, "git_blob_sha1": blob_sha1, "paper_doi": "https://doi.org/10.1145/3764068"},
        "provenance": {"tool_creation": "AI-assisted implementation",
                       "operator_self_reported": operator, "operator_identity_verified": False,
                       "operator_note": "A label does not establish personal execution or reviewer competence",
                       "tool_sha256": tool_sha256},
        "environment": {"python": sys.version, "implementation": platform.python_implementation(),
                        "platform": platform.platform(), "external_packages": []},
        "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "elapsed_seconds_before_writing": time.perf_counter() - started,
        "analysis": analysis}
    curve_fields = ["input_limit", "mutations_found", "denominator", "percent", "rounded_percent",
                    "paper_rounded_percent", "matches_paper"]
    project_fields = ["project", "rows", "killed_rows", "killed_rows_missing_index", "qualifying_killed_rows",
                      "discovered_within_500", "discovered_within_20", "discovered_after_20",
                      "conditional_percent_20", "conditional_fraction_defined"]
    project_output = []
    for p in analysis["projects"]:
        q = {k: p[k] for k in project_fields if k != "conditional_percent_20"}
        q["conditional_percent_20"] = p["fraction_20"]["percent"] if p["fraction_20"] else ""
        project_output.append(q)
    loo_fields = ["omitted_project", "remaining_found20", "remaining_discovered500", "percent_20", "change_percentage_points"]
    loo_output = []
    for p in analysis["leave_one_project_out"]:
        q = {k: p[k] for k in loo_fields if k != "percent_20"}
        q["percent_20"] = p["fraction_20"]["percent"] if p["fraction_20"] else ""
        loo_output.append(q)
    contents = {
        "results.json": json.dumps(result, indent=2, ensure_ascii=False) + "\n",
        "curve.csv": _csv_content(curve_fields, analysis["curve"]),
        "projects.csv": _csv_content(project_fields, project_output),
        "leave_one_out.csv": _csv_content(loo_fields, loo_output)}
    output_dir.mkdir(parents=True, exist_ok=False)
    for name, text in contents.items():
        (output_dir / name).write_bytes(text.encode("utf-8"))
    manifest = {"complete": True, "input_sha256": sha256, "tool_sha256": tool_sha256,
                "files": {name: hashlib.sha256(text.encode("utf-8")).hexdigest() for name, text in contents.items()}}
    (output_dir / "manifest.json").write_bytes((json.dumps(manifest, indent=2) + "\n").encode("utf-8"))
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output-dir", type=Path, required=True, help="New directory; never overwrite existing evidence")
    parser.add_argument("--operator", default="unspecified", help="Self-reported, not verified identity")
    args = parser.parse_args(argv)
    try:
        result = run_analysis(args.input, args.output_dir, args.operator)
    except (DataValidationError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    a = result["analysis"]
    print(f"Input verified: {result['source']['sha256']}")
    print(f"Rows: {a['row_counts']['rows']}; distinct discovered mutations: {a['denominator']}")
    print("Input bound | found / denominator | percent | paper rounded | agrees")
    for p in a["curve"]:
        if "matches_paper" in p:
            print(f"{p['input_limit']:11d} | {p['mutations_found']:3d} / {p['denominator']:3d} | {p['percent']:8.5f} | {p['paper_rounded_percent']:13d} | {p['matches_paper']}")
    print(f"Projects: {a['project_count_in_csv']} observed; {a['eligible_project_count']} with a defined conditional fraction")
    print(f"20-input pooled fraction: {a['pooled_fraction_20']['percent']:.8f}%")
    print(f"20-input equal-project mean: {a['equal_project_mean_fraction_20']['percent']:.8f}%")
    if a["leave_one_project_out_range"]:
        bounds = a["leave_one_project_out_range"]
        print(f"Leave-one-project-out range: {bounds['minimum']['fraction_20']['percent']:.8f}% .. {bounds['maximum']['fraction_20']['percent']:.8f}%")
    print("Threshold-set and project-weight checks: PASS")
    print(f"New output directory: {args.output_dir}")
    print(f"Operator label (self-reported): {args.operator}")
    print("Scope: saved-data reanalysis, not full reproduction or personal competence certification.")
    return 0 if a["four_paper_percentages_match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

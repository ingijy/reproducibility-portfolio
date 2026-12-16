from __future__ import annotations
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Iterable

REQUIRED_COLUMNS = ("question1_id", "question2_id")


def audit_crosswalk(rows: Iterable[dict], enforce_one_to_one: bool = True) -> list[dict]:
    """Report structural crosswalk issues without modifying or repairing input."""
    issues: list[dict] = []
    used: dict[str, list[int]] = defaultdict(list)
    seen_pairs: dict[tuple[str, str], int] = {}
    for row_index, row in enumerate(rows, start=2):
        left = str(row.get("question1_id", "") or "").strip()
        right = str(row.get("question2_id", "") or "").strip()
        pair = f"{left} <> {right}"
        if not left or not right:
            issues.append({"row": row_index, "severity": "error", "code": "missing_endpoint",
                           "pair": pair, "details": "Both question1_id and question2_id are required."})
            continue
        if left == right:
            issues.append({"row": row_index, "severity": "error", "code": "self_pair",
                           "pair": pair, "details": "A variable cannot be matched to itself."})
        unordered = tuple(sorted((left, right)))
        if unordered in seen_pairs:
            issues.append({"row": row_index, "severity": "warning", "code": "duplicate_pair",
                           "pair": pair, "details": f"Same unordered pair already appears on row {seen_pairs[unordered]}."})
        else:
            seen_pairs[unordered] = row_index
        if enforce_one_to_one:
            for endpoint in (left, right):
                if used[endpoint]:
                    issues.append({"row": row_index, "severity": "error", "code": "endpoint_reused",
                                   "pair": pair, "details": f"{endpoint} already appears on row(s) {', '.join(map(str, used[endpoint]))}; strict one-to-one mapping is violated."})
                used[endpoint].append(row_index)
        else:
            used[left].append(row_index)
            used[right].append(row_index)
        raw_score = row.get("match_score", "")
        if raw_score not in (None, ""):
            try:
                score = float(raw_score)
                if not math.isfinite(score) or not -1.0 <= score <= 1.0:
                    raise ValueError
            except (TypeError, ValueError):
                issues.append({"row": row_index, "severity": "warning", "code": "invalid_score",
                               "pair": pair, "details": f"match_score must be finite and within [-1, 1], got {raw_score!r}."})
    return issues


def audit_csv(input_path: str | Path, output_dir: str | Path, enforce_one_to_one: bool = True) -> list[dict]:
    source = Path(input_path)
    with source.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = [name for name in REQUIRED_COLUMNS if name not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"Crosswalk CSV is missing required column(s): {', '.join(missing)}")
        rows = list(reader)
    issues = audit_crosswalk(rows, enforce_one_to_one)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "audit.json").write_text(json.dumps({"input": source.name, "rows": len(rows),
        "strict_one_to_one": enforce_one_to_one, "issue_count": len(issues), "issues": issues},
        ensure_ascii=False, indent=2), encoding="utf-8")
    with (out / "audit.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        columns = ["row", "severity", "code", "pair", "details"]
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(issues)
    return issues

#!/usr/bin/env python3
"""Standalone structural QA for crosswalk CSV exports; standard library only."""
from __future__ import annotations
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path


def audit(rows: list[dict[str, str]], strict: bool = True) -> list[dict]:
    issues: list[dict] = []
    used: dict[str, list[int]] = defaultdict(list)
    seen: dict[tuple[str, str], int] = {}
    for line, row in enumerate(rows, 2):
        a = (row.get("question1_id") or "").strip()
        b = (row.get("question2_id") or "").strip()
        pair = f"{a} <> {b}"
        if not a or not b:
            issues.append({"row": line, "severity": "error", "code": "missing_endpoint", "pair": pair})
            continue
        if a == b:
            issues.append({"row": line, "severity": "error", "code": "self_pair", "pair": pair})
        key = tuple(sorted((a, b)))
        if key in seen:
            issues.append({"row": line, "severity": "warning", "code": "duplicate_pair",
                           "pair": pair, "details": f"First seen on row {seen[key]}"})
        else:
            seen[key] = line
        if strict:
            for endpoint in (a, b):
                if endpoint in used:
                    issues.append({"row": line, "severity": "error", "code": "endpoint_reused",
                                   "pair": pair, "details": f"{endpoint} previously used on {used[endpoint]}"})
                used[endpoint].append(line)
        raw = row.get("match_score", "")
        if raw:
            try:
                score = float(raw)
                if not math.isfinite(score) or not -1 <= score <= 1:
                    raise ValueError
            except ValueError:
                issues.append({"row": line, "severity": "warning", "code": "invalid_score", "pair": pair})
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--allow-reused-endpoints", action="store_true",
                        help="allow many-to-many mappings; disables endpoint reuse errors")
    parser.add_argument("--out", type=Path, default=Path("fieldweave-audit"))
    args = parser.parse_args()
    with args.input.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = {"question1_id", "question2_id"} - set(reader.fieldnames or [])
        if missing:
            parser.error("missing required columns: " + ", ".join(sorted(missing)))
        rows = list(reader)
    issues = audit(rows, strict=not args.allow_reused_endpoints)
    args.out.mkdir(parents=True, exist_ok=True)
    payload = {"input": args.input.name, "row_count": len(rows),
               "strict_one_to_one": not args.allow_reused_endpoints,
               "issue_count": len(issues), "issues": issues}
    (args.out / "audit.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    with (args.out / "audit.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["row", "severity", "code", "pair", "details"])
        writer.writeheader()
        writer.writerows(issues)
    print(json.dumps({k: payload[k] for k in ("row_count", "strict_one_to_one", "issue_count")}))
    return 1 if any(x["severity"] == "error" for x in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Standalone structural QA for crosswalk CSV exports; standard library only."""
from __future__ import annotations
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

POLICIES = ("global-one-to-one", "per-instrument-pair", "many-to-many")


def audit(rows: list[dict[str, str]], policy: str) -> list[dict]:
    """Audit structure under an explicit mapping policy; never changes the input.

    global-one-to-one: each variable ID may appear in at most one pair overall.
    per-instrument-pair: each variable may appear once against each counterpart
        instrument; the same variable may legitimately map across multiple
        instrument pairs. Requires question1_instrument_id and
        question2_instrument_id columns.
    many-to-many: endpoint reuse is allowed; duplicate and malformed rows
        remain reportable.
    """
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy {policy!r}; choose one of {POLICIES}")
    if policy == "per-instrument-pair":
        required = {"question1_instrument_id", "question2_instrument_id"}
        missing = required - set(rows[0]) if rows else required
        if missing:
            raise ValueError("per-instrument-pair policy requires columns: " + ", ".join(sorted(missing)))

    issues: list[dict] = []
    any_instrument_identity = any(
        (row.get("question1_instrument_id") or "").strip()
        or (row.get("question2_instrument_id") or "").strip()
        for row in rows
    )
    used: dict[tuple, list[int]] = defaultdict(list)
    seen: dict[tuple[tuple, tuple], int] = {}
    for line, row in enumerate(rows, 2):
        a = (row.get("question1_id") or "").strip()
        b = (row.get("question2_id") or "").strip()
        ia = (row.get("question1_instrument_id") or "").strip()
        ib = (row.get("question2_instrument_id") or "").strip()
        pair = f"{a} <> {b}"
        if not a or not b:
            issues.append({"row": line, "severity": "error", "code": "missing_endpoint", "pair": pair})
            continue
        if bool(ia) != bool(ib):
            issues.append({"row": line, "severity": "error", "code": "incomplete_instrument_identity",
                           "pair": pair, "details": "Provide both instrument IDs or neither; partial identity is ambiguous."})
        elif any_instrument_identity and (not ia or not ib):
            issues.append({"row": line, "severity": "error", "code": "inconsistent_instrument_identity_scope",
                           "pair": pair, "details": "Instrument IDs are present elsewhere in this file; this row must also identify both instruments."})
        endpoint_a = (ia or "", a)
        endpoint_b = (ib or "", b)
        if endpoint_a == endpoint_b:
            issues.append({"row": line, "severity": "error", "code": "self_pair", "pair": pair})
        key = tuple(sorted((endpoint_a, endpoint_b)))
        if key in seen:
            issues.append({"row": line, "severity": "warning", "code": "duplicate_pair",
                           "pair": pair, "details": f"First seen on row {seen[key]}"})
        else:
            seen[key] = line

        if policy == "global-one-to-one":
            endpoint_keys = (("variable", *endpoint_a), ("variable", *endpoint_b))
        elif policy == "per-instrument-pair":
            if not ia or not ib or ia == ib:
                issues.append({"row": line, "severity": "error", "code": "invalid_instrument_pair",
                               "pair": pair, "details": "Both instrument IDs must be present and different."})
                endpoint_keys = ()
            else:
                endpoint_keys = (("pair", a, ia, ib), ("pair", b, ib, ia))
        else:
            endpoint_keys = ()

        for endpoint in endpoint_keys:
            if used[endpoint]:
                issues.append({"row": line, "severity": "error", "code": "endpoint_reused",
                               "pair": pair, "details": f"{endpoint!r} already used on row(s) {used[endpoint]} under {policy}."})
            used[endpoint].append(line)

        raw_score = row.get("match_score", "")
        if raw_score not in (None, ""):
            try:
                score = float(raw_score)
                if not math.isfinite(score) or not -1.0 <= score <= 1.0:
                    raise ValueError
            except (TypeError, ValueError):
                issues.append({"row": line, "severity": "warning", "code": "invalid_score",
                               "pair": pair, "details": f"Invalid score: {raw_score!r}"})
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--policy", choices=POLICIES, required=True,
                        help="mapping cardinality contract; choose explicitly for your crosswalk")
    parser.add_argument("--out", type=Path, default=Path("fieldweave-audit"))
    args = parser.parse_args()
    with args.input.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = {"question1_id", "question2_id"} - set(reader.fieldnames or [])
        if missing:
            parser.error("missing required columns: " + ", ".join(sorted(missing)))
        rows = list(reader)
    try:
        issues = audit(rows, policy=args.policy)
    except ValueError as exc:
        parser.error(str(exc))
    args.out.mkdir(parents=True, exist_ok=True)
    payload = {"input": args.input.name, "row_count": len(rows),
               "policy": args.policy, "issue_count": len(issues), "issues": issues}
    (args.out / "audit.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    with (args.out / "audit.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        columns = ["row", "severity", "code", "pair", "details"]
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(issues)
    print(json.dumps({k: payload[k] for k in ("row_count", "policy", "issue_count")}))
    return 1 if any(x["severity"] == "error" for x in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())

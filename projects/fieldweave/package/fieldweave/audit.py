from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Iterable

REQUIRED_COLUMNS = ("question1_id", "question2_id")
POLICIES = ("global-one-to-one", "per-instrument-pair", "many-to-many")


def audit_crosswalk(rows: Iterable[dict], policy: str, columns: Iterable[str] | None = None) -> list[dict]:
    """Audit crosswalk structure under an explicit cardinality policy.

    global-one-to-one: each instrument-scoped variable may occur in one pair overall.
    per-instrument-pair: a variable may occur once for each counterpart instrument.
    many-to-many: endpoint reuse is allowed; malformed and duplicate rows are still reported.

    If instrument IDs are absent from every row, question IDs are assumed globally unique.
    If any instrument IDs are present, both IDs must be supplied on every non-empty row.
    """
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy {policy!r}; choose one of {POLICIES}")

    rows = list(rows)
    available_columns = set(columns) if columns is not None else (set(rows[0]) if rows else set())
    if policy == "per-instrument-pair":
        missing = {"question1_instrument_id", "question2_instrument_id"} - available_columns
        if missing:
            raise ValueError("per-instrument-pair policy requires columns: " + ", ".join(sorted(missing)))

    any_instrument_identity = any(
        (row.get("question1_instrument_id") or "").strip()
        or (row.get("question2_instrument_id") or "").strip()
        for row in rows
    )
    issues: list[dict] = []
    used: dict[tuple, list[int]] = defaultdict(list)
    seen: dict[tuple[tuple[str, str], tuple[str, str]], int] = {}

    for line, row in enumerate(rows, start=2):
        a = str(row.get("question1_id", "") or "").strip()
        b = str(row.get("question2_id", "") or "").strip()
        ia = str(row.get("question1_instrument_id", "") or "").strip()
        ib = str(row.get("question2_instrument_id", "") or "").strip()
        pair = f"{a} <> {b}"

        if not a or not b:
            issues.append({"row": line, "severity": "error", "code": "missing_endpoint",
                           "pair": pair, "details": "Both question1_id and question2_id are required."})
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
            issues.append({"row": line, "severity": "error", "code": "self_pair",
                           "pair": pair, "details": "A variable cannot be matched to itself."})

        unordered = tuple(sorted((endpoint_a, endpoint_b)))
        if unordered in seen:
            issues.append({"row": line, "severity": "warning", "code": "duplicate_pair",
                           "pair": pair, "details": f"Same unordered pair already appears on row {seen[unordered]}."})
        else:
            seen[unordered] = line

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
                               "pair": pair, "details": f"match_score must be finite and within [-1, 1], got {raw_score!r}."})
    return issues


def audit_csv(input_path: str | Path, output_dir: str | Path, policy: str) -> list[dict]:
    source = Path(input_path)
    with source.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        fieldnames = reader.fieldnames or []
        missing = [name for name in REQUIRED_COLUMNS if name not in fieldnames]
        if missing:
            raise ValueError(f"Crosswalk CSV is missing required column(s): {', '.join(missing)}")
        rows = list(reader)

    issues = audit_crosswalk(rows, policy=policy, columns=fieldnames)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    payload = {"input": source.name, "rows": len(rows), "policy": policy,
               "issue_count": len(issues), "issues": issues}
    (out / "audit.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    with (out / "audit.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        columns = ["row", "severity", "code", "pair", "details"]
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(issues)
    return issues

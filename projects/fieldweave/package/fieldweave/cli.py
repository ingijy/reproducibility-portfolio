from __future__ import annotations
import argparse
from pathlib import Path
from .audit import POLICIES, audit_csv
from .core import compare, load_fields, write_outputs


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="fieldweave",
        description="Compare reporting-form fields locally and produce an evidence-linked crosswalk.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    compare_parser = sub.add_parser("compare", help="Compare two source forms")
    compare_parser.add_argument("left", type=Path)
    compare_parser.add_argument("right", type=Path)
    compare_parser.add_argument("--out", type=Path, default=Path("fieldweave-output"))
    compare_parser.add_argument("--threshold", type=float, default=0.30)

    audit_parser = sub.add_parser("audit-crosswalk", help="Audit an exported crosswalk CSV")
    audit_parser.add_argument("input", type=Path)
    audit_parser.add_argument("--out", type=Path, default=Path("fieldweave-audit"))
    audit_parser.add_argument("--policy", choices=POLICIES, required=True,
                              help="mapping cardinality contract; must be selected explicitly")

    args = parser.parse_args()
    if args.command == "compare":
        if not 0 <= args.threshold <= 1:
            parser.error("--threshold must be between 0 and 1")
        left, right = load_fields(args.left), load_fields(args.right)
        matches = compare(left, right, args.threshold)
        write_outputs(left, right, matches, args.out)
        print(f"Extracted {len(left)} and {len(right)} fields; produced {len(matches)} candidate pairs.")
        print(f"Outputs: {args.out.resolve()}/fields.json, matches.csv, matches.json, report.html")
        print("No fields were automatically merged. Review all candidates against original requirements.")
        return 0

    try:
        issues = audit_csv(args.input, args.out, policy=args.policy)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Audited {args.input}: {len(issues)} structural issue(s) under {args.policy}.")
    print(f"Outputs: {args.out.resolve()}/audit.json, audit.csv")
    if issues:
        print("Review the audit findings before relying on this crosswalk.")
    else:
        print("No structural issues detected under the selected policy.")
    return 1 if any(issue["severity"] == "error" for issue in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())

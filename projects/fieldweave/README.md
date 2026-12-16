# FieldWeave

**Status:** experimental local prototype, v0.3.0. This project is an AI-assisted engineering effort; the artifacts and tests were produced with substantial AI assistance.

FieldWeave is a local-first quality-assurance layer for reporting-form crosswalks. It extracts candidate fields from blank templates, preserves source locators, surfaces heuristic contradictions, and audits crosswalk exports for structural errors. It is not a validated semantic-equivalence engine, grant-management platform, or compliance decision-maker.

## Why this scope

Generic questionnaire matching is already served by projects such as [Harmony](https://github.com/harmonydata/harmony). FieldWeave therefore focuses on auditability and structural QA rather than replacing semantic matchers.

## Current capabilities

- Read CSV, XLSX/XLSM, text-based PDF, and DOCX templates.
- Preserve row, worksheet, page, paragraph, and table locators.
- Extract limited explicit form metadata (assessment stage, respondent, age group).
- Generate candidate pairs with lexical diagnostic scores and heuristic conflict flags.
- Audit crosswalk CSVs for missing endpoints, self-pairs, duplicate pairs, reused endpoints under a strict global one-to-one policy, and invalid scores.
- Export CSV, JSON, and HTML reports.
- Process locally; no model API or network call is required.

## Important limitations

- Candidate scores are lexical diagnostics, not probabilities.
- Heuristic metadata and contradiction extraction is incomplete and may be wrong.
- Scanned PDFs, complex layouts, nested logic, skip patterns, denominators, and response scales are not reliably interpreted.
- No automatic semantic merge or funder submission is performed.
- Do not use personal or sensitive client-level data.
- No real user validation or product-market fit is established.

## Reproduction

From the full source distribution:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e .
pip install pytest
pytest -q
python scripts/evaluate_synthetic.py
python scripts/reproduce_harmony_one_to_one.py
python scripts/exhaustive_harmony_one_to_one.py
```

The finite enumeration and Harmony reproduction isolate the upstream crosswalk-selection bookkeeping; they do not execute Harmony's full package, parser, embedding model, or API.

## Research artifacts

- [Competitive source audit](COMPETITIVE_AUDIT.md)
- [Validation record](VALIDATION.md)
- [Exhaustive finite result](benchmarks/harmony_one_to_one_exhaustive.json)
- [Reproduction script](scripts/reproduce_harmony_one_to_one.py)
- [Exhaustive script](scripts/exhaustive_harmony_one_to_one.py)
- [Proposed minimal patch](patches/harmony-one-to-one-fix.patch)

## Provenance

Inspected Harmony source commit: `7a621e1cfec0e7e08044a2301466ae22388da7f5`.
Inspected file blob SHA: `74981421abcdfe6c3eefeaac701b33c6565a0321`.

The patch has not been submitted to Harmony and has not been approved by its maintainers. The finding should be independently confirmed against the intended semantics before upstream submission.

# FieldWeave

**Status:** experimental local prototype, v0.6.0. This is an AI-assisted engineering effort. The complete installable Python package source (v0.6.0) is preserved in [`package/`](package/), with its own README, pyproject, tests, examples, and CLI. The standalone audit utility below remains available for quick one-file use.

FieldWeave explores evidence-linked quality assurance for reporting-form crosswalks. It is not a validated semantic-equivalence engine, grant-management platform, or compliance decision-maker.

## Current research boundary

Generic questionnaire matching is already served by [Harmony](https://github.com/harmonydata/harmony). FieldWeave should not compete as another generic matcher. The more defensible hypothesis is a local quality-assurance layer that checks exported mappings for structural constraints and preserves provenance for human review.

## Full local package

Install and use the full product from [`package/README.md`](package/README.md). Version 0.6.0 supports CSV/XLSX/PDF/DOCX extraction, evidence-linked lexical candidate comparison, HTML/CSV/JSON output, explicit crosswalk cardinality audits, and source-cited numeric subset checks.

The new `audit-values` command uses Decimal arithmetic to compare observations only when period, group key, and unit align. Missing counterpart observations are warnings, not zeros. The CDC PM-9 ≤ PM-8 example includes both a valid dataset and a deliberate violation; see [the validation record](VALIDATION.md) and [the subset-rule documentation](package/docs/SUBSET_CONSTRAINTS.md).

## Standalone crosswalk audit utility

The file `audit_crosswalk.py` is standard-library-only and can be run directly:

```bash
python audit_crosswalk.py crosswalk.csv --policy global-one-to-one --out audit-output
```

Required CSV columns: `question1_id`, `question2_id`. Optional columns: `match_score`, `question1_instrument_id`, `question2_instrument_id`.

An explicit policy is mandatory: `--policy global-one-to-one`, `--policy per-instrument-pair` (requires instrument ID columns), or `--policy many-to-many`. The audit checks missing endpoints, self-pairs, duplicate unordered pairs, endpoint reuse under the selected policy, and non-finite or out-of-range scores. It never modifies or repairs the source CSV. A non-zero exit code indicates at least one error-severity finding. Run regression tests with `pytest -q` from this directory.

## Harmony one-to-one investigation

See [COMPETITIVE_AUDIT.md](COMPETITIVE_AUDIT.md), [multi-instrument policy research](docs/MULTI_INSTRUMENT_POLICY_RESEARCH.md), [Harmony R threshold discrepancy](docs/HARMONY_R_THRESHOLD_DISCREPANCY.md), [actual R runtime test](r-tests/test_harmonydata_0_3_3.R), [upstream report draft](docs/UPSTREAM_REPORT_DRAFT.md), [VALIDATION.md](VALIDATION.md), the [reproduction script](scripts/reproduce_harmony_one_to_one.py), the [finite enumeration](scripts/exhaustive_harmony_one_to_one.py), and the [recorded enumeration results](benchmarks/harmony_one_to_one_exhaustive.json).

The Python finding is an isolated reproduction of selection bookkeeping at a pinned upstream commit. The R port also has a source/documentation mismatch in signed-threshold handling. The Harmony R 0.3.3 threshold and three-instrument one-to-one behaviors have now been reproduced against the actual CRAN package in R 4.4 CI, without calling its API or embedding model. The Python package itself has not been executed end-to-end. The proposed patch has not been submitted upstream. Confirm the intended one-to-one semantics with maintainers before considering submission.

## Limits

- Structural consistency is not semantic correctness.
- The lexical candidate generator in the full local prototype is not validated; scores are not probabilities.
- The 24-pair fixture is manually constructed and in-sample.
- No real funder forms, real crosswalk exports, or external domain-expert reviews have yet validated product usefulness.
- No user time savings, error reduction, or willingness to pay have been measured.
- Do not use personal or sensitive client-level data.

## Provenance

Inspected Harmony source commit: `7a621e1cfec0e7e08044a2301466ae22388da7f5`.
Inspected source file blob SHA: `74981421abcdfe6c3eefeaac701b33c6565a0321`.

All recorded local tests and experiments were assistant-executed. They are not represented as the user's personal manual execution or independent external validation.

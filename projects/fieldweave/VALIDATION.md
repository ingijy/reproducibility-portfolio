# Validation record

Date: 2026-12-16
Current package version: 0.6.0 (historical sections retain their original version labels).
Execution: assistant-run; local runs and GitHub Actions are distinguished below.

## Crosswalk audit policies

The standalone standard-library CLI requires an explicit policy:
- `global-one-to-one`: each instrument-scoped variable can occur in at most one pair overall.
- `per-instrument-pair`: each variable can occur once per counterpart instrument; both instrument ID columns are mandatory.
- `many-to-many`: endpoint reuse is allowed.

Regression tests cover global endpoint reuse, intentional many-to-many reuse, pairwise reuse across different instrument pairs, reuse within a pair, missing instrument IDs, duplicate pairs, self-pairs, missing endpoints, invalid scores, instrument-scoped identity, reversed pair orientation, consistent instrument identity scope, mandatory policy selection, CLI exit codes, output generation, and source-file non-mutation.

## Actual Harmony R 0.3.3 runtime verification

The exact CRAN source tarball `harmonydata_0.3.3.tar.gz` was installed in R 4.4 on GitHub Actions. The tests call the actual exported package functions with controlled inputs; no external Harmony API or embedding model is used.

Run: https://github.com/ingijy/reproducibility-portfolio/actions/runs/49760679299

Observed runtime results:
- Negative similarity -0.80 at threshold 0.60 was excluded.
- Positive similarity exactly +0.60 at threshold 0.60 was excluded.
- Positive similarity +0.80 at threshold 0.60 was included.
- With three one-question instruments and `is_enforce_one_to_one=TRUE`, the package returned two pairs, A_1–B_1 and B_1–C_1, reusing B_1.

The R runtime characterization job passed. This confirms the installed CRAN 0.3.3 runtime exhibits the source-level behaviors. It does not settle whether the one-to-one flag was intended to mean global uniqueness or per-instrument-pair uniqueness; maintainers must confirm the contract.

## Python and R CI

At PR code-verification head `e291476040a12fdda9ad2c0b34efb8dd144ce2f1`:
- Python crosswalk audit job passed: 18 pytest tests, reproduction, equal-score tie case, and finite enumeration.
- Actual Harmony R 0.3.3 runtime job passed, including the explicit installed-package version assertion.
- Earlier portfolio verification passed on Python 3.12 Ubuntu and Windows.

Run: https://github.com/ingijy/reproducibility-portfolio/actions/runs/49761025577

## Bounded Python Harmony reproduction

Inspected source:
- Repository: https://github.com/harmonydata/harmony
- Commit: `7a621e1cfec0e7e08044a2301466ae22388da7f5`
- File blob SHA: `74981421abcdfe6c3eefeaac701b33c6565a0321`

The isolated bookkeeping reproduction selects two pairs that reuse an endpoint under the role-specific-set logic; the global-set control prevents endpoint reuse. The equal-weight tie case also reproduces endpoint reuse.

The exhaustive check covers all strict edge-weight orderings for complete undirected graphs with 3 and 4 nodes. It reports 4/6 and 440/720 violations in these bounded synthetic spaces, respectively, and zero under the global-set control. These proportions are not real-world incidence estimates.

## Product claims not established

- No real grant-report templates or actual funder crosswalk exports have been validated end-to-end.
- No external domain expert has reviewed the detected conflicts.
- No user time savings or error reduction has been measured.
- No real-world privacy/security assessment has been performed.
- No commercial demand or willingness to pay has been tested.

## Reproduction caution

All test results were executed by the assistant or GitHub Actions, not as the user's personal manual reproductions.


## Upstream communication status

A targeted search of open and closed `harmonydata/harmony_r` issues found no matching report about the absolute-value threshold behavior. An issue submission was attempted after runtime confirmation, but the connected GitHub integration returned HTTP 403 (`Resource not accessible by integration`). No upstream issue was created. The ready-to-submit report is preserved in [UPSTREAM_REPORT_DRAFT.md](docs/UPSTREAM_REPORT_DRAFT.md).

The integration has read access to the upstream repository but lacks issue-creation permission. No attempt was made to bypass this access boundary.


## FieldWeave package v0.4.0

The full installable package is now preserved in `package/` rather than only in a local archive.

Local assistant-executed validation in the current container:
- `pytest -q`: 28 passed.
- `python -m compileall -q fieldweave scripts`: passed.
- `python -m pip wheel . --no-deps --no-build-isolation`: built `fieldweave-0.4.0-py3-none-any.whl`.
- `python -m fieldweave.cli compare examples/funder_a.csv examples/funder_b.csv`: extracted 3 and 4 fields and produced 5 candidate pairs.
- `python -m fieldweave.cli audit-crosswalk benchmarks/harmony_one_to_one_repro.csv --policy global-one-to-one`: detected one endpoint-reuse error, wrote JSON/CSV reports, and returned exit code 1 as designed.

The package CLI now requires an explicit mapping policy and returns non-zero for error-severity audit findings. The GitHub Actions workflow has a new package regression job; its remote result is pending.


## Complete FieldWeave v0.4.0 package publication

The full package source now lives in `package/`, including its installable `pyproject.toml`, core extraction/comparison engine, policy-aware audit module, CLI, tests, sample forms, and scripts.

Local assistant-executed validation:
- `pytest -q`: 28 passed.
- `python -m compileall -q fieldweave scripts`: passed.
- Built `fieldweave-0.4.0-py3-none-any.whl` (13,501 bytes).
- Compare CLI extracted 3 and 4 fields and produced 5 candidate pairs.
- Audit CLI detected the synthetic endpoint reuse, wrote JSON/CSV, and returned exit code 1 as designed.

GitHub Actions verification at package PR head `f6055f1bf9e1bca3721d08e4271ce656d2495456`:
- Standalone audit tests and pinned Harmony reproduction: passed.
- Actual Harmony R 0.3.3 runtime characterization: passed.
- FieldWeave v0.4.0 package install and regression suite: passed (23 tests).
- Package compare CLI smoke test: passed.
- Existing reproducibility portfolio CI: Windows and Ubuntu jobs passed.

Workflow run: https://github.com/ingijy/reproducibility-portfolio/actions/runs/49762963475
Portfolio cross-platform run: https://github.com/ingijy/reproducibility-portfolio/actions/runs/49762963539


## FieldWeave v0.4.1 follow-up

A boundary case was found in the new pairwise audit policy: an empty CSV with the required instrument-ID headers should be a valid empty crosswalk, but the initial implementation only inspected the first data row to determine available columns. The audit now accepts the CSV header schema separately from the row collection.

Local assistant-executed checks:
- `pytest -q`: 29 passed.
- `python -m compileall -q fieldweave scripts`: passed.
- Built `fieldweave-0.4.1-py3-none-any.whl`.
- Regression added for an empty pairwise crosswalk with valid headers.

The GitHub Actions rerun passed the new regression and all other jobs. The package suite passed 24 tests in CI; the local suite passed 29 tests. No existing non-empty behavior is intentionally changed.


GitHub Actions for FieldWeave v0.4.1 PR head `30e5f7ec0e1dc6fcaf5d4e8d26880469c96553f5` passed all jobs:
- Standalone audit tests and pinned Harmony reproduction.
- Actual CRAN Harmony R 0.3.3 runtime characterization.
- FieldWeave package regression suite including the empty pairwise crosswalk case.
- Package CLI comparison smoke test.
- Existing portfolio Python 3.12 checks on Ubuntu and Windows.

Workflow: https://github.com/ingijy/reproducibility-portfolio/actions/runs/49763864632
Portfolio cross-platform run: https://github.com/ingijy/reproducibility-portfolio/actions/runs/49763864654


## FieldWeave v0.5.0: public-template validation

GitHub Actions run: https://github.com/ingijy/reproducibility-portfolio/actions/runs/49771470948

All jobs passed at the tested code head:
- Package regression suite: 29 passed.
- Real CLI comparison smoke test: passed.
- Public EPA/CDC template download and extraction assertions: passed.
- Standalone crosswalk audit and pinned Harmony bookkeeping reproduction: passed.
- Actual CRAN Harmony R 0.3.3 runtime characterization: passed.

### EPA workbook

The exact EPA FY24-25 P2 Template 1 workbook was downloaded from the official EPA website:
- SHA-256: `94c41d7198f90632ee2c09f813ae44f1485f8cac4ae2c60d96dac1928b67619c`
- Size: 733,623 bytes
- Worksheets: 80
- Extracted entries: 22 from Aggregate Results and the first Facility sheet.
- Distinct labels: 14.
- Required measure terms found; required section/instruction/total-row noise checks passed.

### CDC performance-measure guidance

The exact CDC PS23-0011 Performance Measures Guidance v2.0 PDF was downloaded through Reginfo:
- SHA-256: `f0a033b7ec2238209a1c4c745a8330daa7b0adc2d3ae1b8164bfb4be52841686`
- Size: 509,101 bytes
- Pages: 12
- Extracted candidates: 40 (includes some table-of-contents and section-heading noise; precision/recall not yet measured).

Validated live extraction:
- PM-8 page 9 -> `unique_people`.
- PM-12 page 11 -> `mixed_context`.
- PM-12 symptom/anatomic-site component -> `events`.
- PM-12 Table B4b component -> `unique_people`.

The source-hash and extraction manifest summary is preserved at [public_template_probe_2026-12-16.json](package/benchmarks/public_template_probe_2026-12-16.json). The workflow artifact retains the downloaded source snapshots for 90 days.

This establishes that the extractor can recover these selected real indicator definitions and counting distinctions from the live public PDF and workbook. It does not establish full-document extraction accuracy, expert agreement, or user value.


## FieldWeave v0.5.0 release candidate: full verification

Latest GitHub Actions run: https://github.com/ingijy/reproducibility-portfolio/actions/runs/49772793619

All jobs passed:
- Package regression suite: 30 passed.
- Distributable wheel build: `fieldweave-0.5.0-py3-none-any.whl`.
- Built wheel installed successfully; runtime version assertion returned 0.5.0.
- Real CLI comparison smoke test passed.
- Live EPA/CDC public document probe passed, including PM-8, PM-12 mixed-context, PM-12 event component, and PM-12 unique-person component assertions.
- Standalone crosswalk audit and Harmony bookkeeping reproduction passed.
- Actual CRAN Harmony R 0.3.3 runtime characterization passed.

Wheel SHA-256: `5832bfb91cc4aeb877a68211c0a2d61c97f715c48a782ea2a08a6baef40683f8`.

The wheel is also preserved as a GitHub Actions artifact named `fieldweave-v0.5.0-wheel` for this workflow run.


## FieldWeave v0.6.0: source-cited numeric subset validation

GitHub Actions run: https://github.com/ingijy/reproducibility-portfolio/actions/runs/49773973982

All three jobs passed:
- Package regression suite: 40 passed.
- Built and installed FieldWeave 0.6.0 wheel; runtime version assertion passed.
- Existing compare CLI smoke test passed.
- CDC PM-9 <= PM-8 valid observations returned 0 errors and 0 warnings.
- Deliberately invalid PM-9 > PM-8 observations returned 1 error and non-zero CLI status.
- Standalone crosswalk tests and Harmony finite reproduction passed.
- Actual CRAN Harmony R 0.3.3 runtime characterization passed.
- Live EPA/CDC public-template extraction assertions passed.

The subset auditor uses Decimal arithmetic and only compares observations with identical period, group key, and unit. Missing counterparts produce warnings; no missing value is silently treated as zero. The rule JSON preserves the CDC source citation and page reference.

The workflow now preserves a separate distributable artifact named `fieldweave-v0.6.0-wheel`; the artifact from this final run is pending upload after the workflow configuration rename.


## FieldWeave v0.6.0: numeric subset constraint validation

Latest full GitHub Actions run: https://github.com/ingijy/reproducibility-portfolio/actions/runs/49774293473

All jobs passed:
- Package regression suite: 40 passed.
- Built and installed `fieldweave-0.6.0-py3-none-any.whl`; runtime version assertion passed.
- Valid CDC PM-9 <= PM-8 example: 0 errors, 0 warnings.
- Deliberately invalid PM-9 > PM-8 example: 1 error and non-zero CLI exit status.
- Compare CLI smoke test passed.
- Live EPA/CDC public-template extraction probe passed.
- Standalone crosswalk audit and Harmony reproduction passed.
- Actual CRAN Harmony R 0.3.3 runtime characterization passed.

Wheel SHA-256: `4a1ed4a73d6d11032114bc7cec510c29b73ea10f348c00543e07d70c4abcf199` (17,722 bytes).

The CDC rule is source-cited to PS23-0011 page 9. Observations are compared only for matching period, group key, and unit. Decimal arithmetic is used; missing counterpart observations are warnings and are not treated as zero. The full rules and sample data are in `package/examples/cdc_subset_rules.json`, `cdc_observations_valid.csv`, and `cdc_observations_invalid.csv`.


## FieldWeave v0.6.0 post-release audit hardening

Date: 2026-12-16. These are narrow fail-closed input-validation fixes to the existing numeric subset auditor; the package version and valid-data comparison semantics remain unchanged.

### PR #8 — unevaluable rules and malformed rule documents

[PR #8](https://github.com/ingijy/reproducibility-portfolio/pull/8) addresses two cases:
- If neither the subset nor superset metric has any valid observations, the auditor now emits an error-level `rule_metrics_not_observed` finding instead of returning an empty success.
- The JSON rule document, its `rules` array, and each rule object are validated before use. The direct Python API also rejects non-object rule entries.

Regression coverage includes empty observations with the required schema, malformed JSON roots, non-object rule entries, and direct API calls.

The final merged-code workflow [run #109](https://github.com/ingijy/reproducibility-portfolio/actions/runs/49820525861) passed the FieldWeave package suite (**44 tests**), wheel build/install, CLI smoke tests, valid and deliberately invalid CDC subset examples, and live public-template probes. The initial attempt had two malformed test-fixture newline escapes; those were corrected before the passing run.

### PR #9 — empty rule lists

[PR #9](https://github.com/ingijy/reproducibility-portfolio/pull/9) rejects an empty `rules` list. Without this check, a blank or accidentally emptied rules file could return success despite evaluating no constraint.

The final merged-code workflow [run #110](https://github.com/ingijy/reproducibility-portfolio/actions/runs/49822644194) passed the FieldWeave package suite (**45 tests**), wheel build/install, CLI smoke tests, CDC positive/negative examples, public-template probes, standalone crosswalk tests, and the actual Harmony R runtime characterization.

### Scope and remaining limits

These fixes establish fail-closed behavior for the tested empty/malformed configuration cases. They do not establish that every rule is scientifically appropriate, that source metric identifiers are semantically correct, or that real reporting datasets are complete. One-sided missing counterparts remain warnings rather than assumed zeros. Decimal arithmetic, period/group alignment, unit matching, and the source-cited CDC subset rule are unchanged.

Both changes are merged into `main`. No new scientific finding, product-market-fit claim, or external user adoption is implied by these software-quality fixes.


## FieldWeave v0.6.0 — 2026-12-17 input-integrity follow-up

Three additional fail-closed cases were found by inspecting how Python's standard parsers handle ambiguous input. The package version and valid-input comparison semantics remain unchanged.

### PR #11 — duplicate CSV header names

[PR #11](https://github.com/ingijy/reproducibility-portfolio/pull/11) rejects duplicate observation CSV headers before DictReader can collapse same-named columns into one dictionary key. Regression cases cover duplicate required (value) and optional (notes) columns.

Merged commit: 1e78ac66df825994d502f212938c8062639ae80d.

### PR #12 — short and overlong CSV rows

[PR #12](https://github.com/ingijy/reproducibility-portfolio/pull/12) rejects rows whose number of cells differs from the header. Extra cells can no longer be silently discarded, and missing trailing cells can no longer be mistaken for explicitly blank values (including the documented blank group_key → all convention).

Merged commit: cd14bbca31cbce40156a61120c69e661cdc496d4.

### PR #13 — duplicate JSON object keys

[PR #13](https://github.com/ingijy/reproducibility-portfolio/pull/13) parses rule documents with an object-pairs hook and rejects duplicate keys at every nesting level. Regression cases cover duplicate top-level rules and nested subset_metric keys.

Merged commit: 208be84a8a01ca5df3f800bd60ca082322bbc952.

Together, PRs #11–#13 add six regression tests. The previous fully recorded package-suite baseline was 45 tests (PR #9); the resulting source suite is expected to contain 51 tests. This 51-test total is an expectation from the test additions, not a test result claimed for these commits.

### CI evidence correction

The workflow runs associated with the subsequent commits #322, #327 and #332 were named Reproduce public-data study and executed studies/python-pbt/run_checks.py. They are not FieldWeave package test runs and must not be cited as validation of PRs #11–#13.

### Dedicated package CI

[PR #14](https://github.com/ingijy/reproducibility-portfolio/pull/14) added .github/workflows/fieldweave-package.yml, a path-filtered matrix for Ubuntu 24.04 and Windows 2022 with Python 3.10 and 3.12. It runs the complete package suite, builds a wheel, installs the wheel, and smoke-tests compare plus valid/invalid subset CLI exit codes.

[PR #15](https://github.com/ingijy/reproducibility-portfolio/pull/15) corrected the wheel smoke test to run outside the source checkout and explicitly assert that the imported module comes from site-packages; otherwise the checkout itself could shadow the installed wheel.

Merged commits: 7c7e55f4900daa70a6de0cffab9e458c026c3fe3 and d6b955dcad632a5dd02b04cfc88f12f8df15fd7a.

Status at this record: the dedicated workflow is present on main, but I have not obtained a corresponding run for its four-job matrix. The package tests, wheel-install isolation and CLI smoke tests therefore remain pending hosted verification. Do not interpret the unrelated PBT workflow runs as substitutes. The first dedicated run should be checked before claiming the new matrix is operational.

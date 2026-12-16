# Validation record

Date: 2026-12-16
Prototype version: 0.3.x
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

# Validation record

Date: 2026-12-16
Prototype version: 0.3.x
Execution: assistant-run; local runs and GitHub Actions are distinguished below.

## Crosswalk audit policies

The standalone standard-library CLI requires an explicit policy:
- `global-one-to-one`: each instrument-scoped variable can occur in at most one pair overall.
- `per-instrument-pair`: each variable can occur once per counterpart instrument; both instrument ID columns are mandatory.
- `many-to-many`: endpoint reuse is allowed.

Regression tests cover global endpoint reuse, intentional many-to-many reuse, pairwise reuse across different instrument pairs, reuse within a pair, missing instrument IDs, duplicate pairs, self-pairs, missing endpoints, invalid scores, instrument-scoped identity, and refusal to silently choose a default policy.

## Latest GitHub Actions verification

PR #1 head: `302e6ab51de2274fb2ac30809fd516458665ff5b`
PR: https://github.com/ingijy/reproducibility-portfolio/pull/1

- FieldWeave crosswalk audit: SUCCESS — https://github.com/ingijy/reproducibility-portfolio/actions/runs/49757844804
  - Python 3.12, Ubuntu.
  - 10 pytest tests passed.
  - Pinned-source Harmony reproduction, equal-score tie reproduction, and exhaustive finite enumeration completed successfully.
- Existing reproducibility portfolio verification: SUCCESS — https://github.com/ingijy/reproducibility-portfolio/actions/runs/49757844817
  - Python 3.12 Ubuntu job passed.
  - Python 3.12 Windows job passed.

An earlier CI run correctly caught one stale test that still relied on the removed implicit global policy default. The test was changed to pass the policy explicitly, and the latest FieldWeave run passed. This is recorded as a useful regression caught by CI, not hidden.

## Bounded Harmony reproduction

Inspected source:
- Repository: https://github.com/harmonydata/harmony
- Commit: `7a621e1cfec0e7e08044a2301466ae22388da7f5`
- File blob SHA: `74981421abcdfe6c3eefeaac701b33c6565a0321`

The isolated bookkeeping reproduction selects two pairs that reuse an endpoint under the role-specific-set logic; the global-set control prevents endpoint reuse. The equal-weight tie case also reproduces endpoint reuse.

The exhaustive check covers all strict edge-weight orderings for complete undirected graphs with 3 and 4 nodes. It reports 4/6 and 440/720 violations in these bounded synthetic spaces, respectively, and zero under the global-set control. These proportions are not real-world incidence estimates.

The full Harmony package, parser, embedding model, API, and upstream test suite were not executed. An outbound `git clone` attempt failed because this environment could not resolve github.com; source inspection used the connected GitHub repository tool instead.

## Earlier prototype checks

The full local FieldWeave v0.3.0 prototype previously recorded 18 passing tests and a successful wheel build. Those checks are separate from the current 10-test standalone audit suite.

The 24-pair semantic candidate benchmark is manually constructed and in-sample. Its reported retrieval precision and recall do not establish general semantic matching accuracy.

## Product claims not established

- No real grant-report templates or actual funder crosswalk exports have been validated end-to-end.
- No external domain expert has reviewed the detected conflicts.
- No user time savings or error reduction has been measured.
- No real-world privacy/security assessment has been performed.
- No commercial demand or willingness to pay has been tested.

## Reproduction caution

All test results were executed by the assistant or GitHub Actions, not as the user's personal manual reproductions.


## Harmony R 0.3.3 threshold source audit

Inspected CRAN package metadata:
- Package version: `harmonydata 0.3.3`
- Publication date in DESCRIPTION: 2026-12-12
- DESCRIPTION blob SHA: `9ae0b95d278b5d4d0cffd6b418e85a78bc2e4db8`
- R implementation blob SHA: `6aad52c46c3cb2d1a30fbaa917c353f9e3038cc6`

The R Rd documentation states the threshold applies to the absolute match value, but the inspected source compares the raw signed score with `>`. The Python implementation uses absolute values and `>=`. A source-level truth table and three pytest regressions cover negative similarity and the exact-threshold boundary. This is not an R runtime test.

## Latest verification after R threshold addition

PR head at code verification: `769127a9856f7f0751f4b2c58f3044edf47bf5c3`
- FieldWeave CI: SUCCESS — https://github.com/ingijy/reproducibility-portfolio/actions/runs/49758353881
  - 13 pytest tests passed.
  - Python one-to-one reproduction, equal-score tie case, exhaustive enumeration, and R threshold truth-table script completed successfully.
- Existing portfolio CI: SUCCESS — https://github.com/ingijy/reproducibility-portfolio/actions/runs/49758353809
  - Ubuntu and Windows verification jobs both passed.

These are CI and source-mirror results. The R package was not executed because R is unavailable. Maintainer review is still needed before treating either candidate issue as an upstream-confirmed defect.

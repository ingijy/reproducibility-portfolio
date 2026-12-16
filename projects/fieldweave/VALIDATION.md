# Validation record

Date: 2026-12-16
Prototype version: 0.3.0
Execution: assistant-run in an isolated working directory

## Local checks

| Check | Result |
|---|---|
| `pytest -q` | 18 passed |
| `python scripts/reproduce_harmony_one_to_one.py` | Expected endpoint reuse reproduced; global-set control unique |
| `python scripts/exhaustive_harmony_one_to_one.py` | 4/6 and 440/720 violations under isolated current logic; zero in global-set control |
| `python scripts/evaluate_synthetic.py` | Legacy lexical precision 0.188 / recall 0.375; v0.2 candidate retrieval precision 0.381 / recall 1.000 |
| `pip wheel . --no-deps --no-build-isolation` | Wheel built successfully |

The 24-pair semantic benchmark is manually constructed and in-sample. It is useful for regression testing but does not establish general field-matching accuracy. Its reported 100% recall is limited to the eight intended positive examples in that fixture; precision is only 38.1%.

The exhaustive Harmony check covers all strict edge-weight orderings for complete undirected graphs of 3 and 4 nodes. It does not cover tied weights, arbitrary sparse graphs, the complete Harmony runtime, or real-world occurrence rates.

## Earlier failed build command

`python -m build --wheel --no-isolation` failed because the environment's `build` package was not executable as the PyPA build frontend. This was an environment/tooling issue, not a package source failure. The equivalent wheel build using `pip wheel . --no-deps --no-build-isolation` succeeded.

## Product claims not established

- No real grant-report templates or actual funder crosswalk exports have been validated end-to-end.
- No external domain expert has reviewed the detected conflicts.
- No user time savings or error reduction has been measured.
- No real-world privacy/security assessment has been performed.
- No commercial demand or willingness to pay has been tested.

## Reproduction caution

All test results above were executed by the assistant in the recorded environment. They must not be represented as the user's personal manual execution or independent external validation.

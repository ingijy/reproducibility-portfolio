# Validation record

Date: 2026-12-16
Prototype version: 0.3.x
Execution: assistant-run; local runs and GitHub Actions are distinguished below.

## Crosswalk audit policies

The standalone standard-library CLI supports three explicit policies:
- `global-one-to-one`: endpoint can occur in at most one pair overall.
- `per-instrument-pair`: endpoint can occur once per counterpart instrument; instrument ID columns are mandatory.
- `many-to-many`: endpoint reuse is allowed.

Regression tests cover global endpoint reuse, intentional many-to-many reuse, pairwise reuse across different instrument pairs, duplicate pair detection, self-pairs, missing endpoints, invalid scores, and refusal to silently weaken pairwise mode when instrument IDs are absent.

## Recorded checks

| Check | Result |
|---|---|
| Earlier FieldWeave prototype suite | 18 passed (v0.3.0 local record) |
| Standalone audit utility initial suite | 3 passed (earlier commit) |
| Updated policy-specific suite | Pending GitHub Actions for current PR head |
| Harmony isolated reproduction | Expected endpoint reuse reproduced; global-set control unique |
| Exhaustive strict-weight enumeration | 4/6 (3 nodes), 440/720 (4 nodes) violations under inspected role-specific logic; zero under global-set control |
| Wheel build | Earlier v0.3.0 build succeeded using pip wheel |

The 24-pair semantic benchmark is manually constructed and in-sample. It is useful for regression testing but does not establish general field-matching accuracy.

The exhaustive Harmony check covers all strict edge-weight orderings for complete undirected graphs of 3 and 4 nodes. It does not cover tied weights, arbitrary sparse graphs, the complete Harmony runtime, or real-world occurrence rates.

## Environment limitation

A direct `git clone` attempt from this execution environment failed because outbound DNS/network access to github.com was unavailable. Source inspection therefore used the connected GitHub repository tool. The full Harmony package and its upstream tests were not executed in this environment.

## Product claims not established

- No real grant-report templates or actual funder crosswalk exports have been validated end-to-end.
- No external domain expert has reviewed the detected conflicts.
- No user time savings or error reduction has been measured.
- No real-world privacy/security assessment has been performed.
- No commercial demand or willingness to pay has been tested.

## Reproduction caution

All test results were executed by the assistant or GitHub Actions, not as the user's personal manual reproductions.

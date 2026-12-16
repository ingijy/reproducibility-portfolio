# Evidence register

Implementation, experiments, and documentation use substantial AI assistance. The records below distinguish upstream acceptance, automated execution, and a limited research-data analysis.

## Accepted and released upstream

| Contribution | Primary sources | Verified scope |
| --- | --- | --- |
| Tied HAR matches | [playwright-advanced-har #143](https://github.com/NoamGaash/playwright-advanced-har/pull/143), [v1.5.0](https://github.com/NoamGaash/playwright-advanced-har/releases/tag/v1.5.0) | Maintainer-merged, opt-in round-robin selection. It is not enabled by default. |
| POST-body matching | [playwright-advanced-har #144](https://github.com/NoamGaash/playwright-advanced-har/pull/144), [v1.5.0](https://github.com/NoamGaash/playwright-advanced-har/releases/tag/v1.5.0) | Identical nonempty POST bodies match before JSON parsing. No general semantic-equivalence claim. |
| Unsupported HAR URL diagnostics | [pywrkr #401](https://github.com/kurok/pywrkr/pull/401), [v3.0.0](https://github.com/kurok/pywrkr/releases/tag/v3.0.0) | Reports skipped ws, wss, and ftp entries. Does not add WebSocket or FTP replay. |

## Recorded automated validation

| Record | What can be checked |
| --- | --- |
| [pywrkr validation job](https://github.com/ingijy/har-replay-check/actions/runs/49337905270/job/151824707990) | The AI-orchestrated job records 2 expected baseline failures, then 305 passing HAR tests and a full-suite result of 2,863 passed / 22 skipped. Counts overlap and must not be added. |
| [HAR Replay Check v0.2.0](https://github.com/ingijy/har-replay-check/releases/tag/v0.2.0) | Public offline tool, examples, and reproducible comparisons. |
| [HAR six-job workflow](https://github.com/ingijy/har-replay-check/actions/runs/49291519901) | Six successful jobs at the recorded revision. This is historical evidence, not a claim about every future commit. |
| [Historical Node 24 job](https://github.com/ingijy/har-replay-check/actions/runs/49287730000/job/151646759562) | 50 tests passed in that job. Test cases are not an independent statistical sample. |
| [Python PBT workflow](https://github.com/ingijy/reproducibility-portfolio/actions/workflows/reproduce.yml) | The latest displayed run records source retrieval, digest verification, targeted tests, full saved-data analysis, and an evidence archive on each configured OS. Judge actual job conclusions, not just the presence of a workflow file. |
| [FieldWeave v0.6.0 validation](https://github.com/ingijy/reproducibility-portfolio/actions/runs/49774293473) | 40 package tests; wheel build and install with version assertion; valid and deliberately invalid CDC subset examples; live EPA/CDC extraction probe; standalone audit and Harmony checks. This is assistant-orchestrated CI evidence, not expert review or a user-run test. |

## Internal repository quality fixes (2026-12-16)

These are changes to repositories owned by the portfolio author. They are **not** external upstream contributions or evidence of third-party adoption.

| Repository change | Merged record | Hosted validation |
| --- | --- | --- |
| FieldWeave: fail closed when neither metric in a subset rule has valid observations; validate malformed rule documents and direct API inputs. | [Portfolio PR #8](https://github.com/ingijy/reproducibility-portfolio/pull/8) | [Run #109](https://github.com/ingijy/reproducibility-portfolio/actions/runs/49820525861): 44 package tests plus wheel/CLI/CDC/public-template checks. |
| FieldWeave: reject an empty subset-rule list so an empty configuration cannot silently report success. | [Portfolio PR #9](https://github.com/ingijy/reproducibility-portfolio/pull/9) | [Run #110](https://github.com/ingijy/reproducibility-portfolio/actions/runs/49822644194): 45 package tests plus wheel/CLI/CDC/public-template and Harmony checks. |
| Wheel Deps Diff: distinguish an actual `extra` marker variable from operator-like text inside quoted marker values. | [Wheel Deps Diff PR #2](https://github.com/ingijy/wheel-deps-diff/pull/2) | [Run #26](https://github.com/ingijy/wheel-deps-diff/actions/runs/49827463346): Ubuntu Python 3.10/3.12, Windows Python 3.14, and action integration passed with packaging 26.4. |
| HAR Replay Check: validate `parseHar()` input type and preserve BOM handling. | [HAR Replay Check PR #2](https://github.com/ingijy/har-replay-check/pull/2) | [Run #12](https://github.com/ingijy/har-replay-check/actions/runs/49828078351): 51 tests and browser, engine, POST replay, Robot Framework, and packaging jobs passed. |

The FieldWeave fixes preserve the existing rule semantics: aligned observations still use Decimal arithmetic, and one-sided missing counterparts remain warnings rather than assumed zeros. The Wheel Deps Diff change preserves fail-closed handling for unsupported extra operators. The HAR parser change returns the same typed input error for invalid argument types rather than leaking a TypeError.

These results demonstrate the recorded behavior under the stated CI environments only. They do not establish expert review, external user adoption, or product-market fit.
 
## Public-data analysis

The [Python PBT report](studies/python-pbt/REPORT.md) documents a reanalysis of selected results from the authors' released measurements. Input identities are pinned to a commit and Git blob hashes; the main CSV also has a fixed SHA-256. All computation after retrieval uses Python's standard library and makes no network calls.

The original project experiments were not rerun. This analysis cannot validate how the source measurements were generated. Its project-weighting extension is explicitly exploratory, without population confidence intervals, significance tests, or a research-error claim.

## Provenance

AI assistance includes implementation, documentation, analysis, and execution. The command-line operator label is self-reported and does not authenticate a person. The linked records do not represent Anatole's independent manual runs or certify his understanding of the original paper.

Maintainer acceptance is external adoption evidence for a specific change. It is not an endorsement of this entire portfolio. No formal AEC review, artifact badge, or committee membership is claimed.

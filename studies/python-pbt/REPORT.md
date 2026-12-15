# Public artifact study: Python property-based testing

**Outcome:** a standard-library reanalysis of the authors' fixed public CSV recovers all four reported Section 5.2 / Figure 24 percentages. An exploratory extension shows how the 20-input summary varies by project and weighting. This is an AI-assisted public portfolio study, not an official AEC evaluation or a personal manual reproduction by Anatole.

## Claim, evidence and scope

Savitha Ravi and Michael Coblenz's [OOPSLA 2025 paper](https://doi.org/10.1145/3764068), *An Empirical Evaluation of Property-Based Testing in Python*, reports how many discovered mutations were found within specified input budgets. This study uses their [repository at commit 29ef46af8d3a966118bf33890da9468c31422fa2](https://github.com/ucsd-salad/python-pbt-eval/tree/29ef46af8d3a966118bf33890da9468c31422fa2) and the saved `mutation-testing/data/param_sweep_times_df.csv`.

The 4,004,007-byte CSV has SHA-256 `466d767afe98e0addfcfd1c63f9273d624ddc6fbdb08fb6215080ba98ad8cea4`. Retrieval and analysis verify its identity. The retrieval script also preserves the authors' notebook, documentation, and license without modification.

This checks calculations from released measurements. It does not regenerate mutants, run the original project tests, assess mutation testing as a measure of real bugs, or award any artifact badge.

## Method and denominator

Following the notebook's relevant aggregation, retain `Killed` rows with a valid discovery index, convert the zero-based index to a one-based input count, and take the minimum count for each `(filename, mutation)` key. The project namespace prevents equal mutation IDs in different projects from being merged.

The denominator is **337 distinct keys with an observed discovery within 500 inputs**, not all mutants or CSV rows.

The input contains 37,247 rows: 8,674 `Killed` and 28,573 `Survived`. Of the killed rows, 7,461 have missing indices; 1,213 qualifying rows yield 337 distinct keys. One `Survived` row has a present index; it remains excluded by the status rule and is counted separately. These counts document the filter without inferring why an index is missing or alleging a data defect. Invalid present indices cause failure.

Earlier project results, including low 20-input counts for `hpack` and `hyperlink`, had already been seen when the [bounded protocol](PROTOCOL.md) was written. The extension is exploratory, not blind or preregistered. All eligible projects and every single-project omission are reported, with exact rational arithmetic before display rounding.

## Numerical agreement

| Input budget | Discovered / 337 | Recomputed | Paper, rounded |
| ---: | ---: | ---: | ---: |
| 1 | 185 / 337 | 54.89614% | 55% |
| 20 | 257 / 337 | 76.26113% | 76% |
| 100 | 291 / 337 | 86.35015% | 86% |
| 350 | 322 / 337 | 95.54896% | 96% |

All four rounded values agree. Complete threshold counts are emitted to `curve.csv` and `results.json`.

## Descriptive project sensitivity

The CSV contains 37 project labels. Only 26 have a qualifying discovery. The other 11 conditional fractions are undefined and are listed explicitly; the equal-project mean excludes them rather than assigning zero. The relation between these 37 labels and the paper's full project corpus was not audited.

| Summary at 20 inputs | Result |
| --- | ---: |
| Pooled fraction, weighting each qualifying mutation equally | 257/337 = **76.26113%** |
| Mean giving each of 26 eligible projects equal weight | **89.97300%** |
| Macro minus pooled | **13.71187 percentage points** |
| Minimum after one project is omitted | **73.42193%**, omitting `datatyping` (221/301) |
| Maximum after one project is omitted | **88.11189%**, omitting `hpack` (252/286) |

Project fractions range from `hyperlink`'s 2/29 (6.89655%) to 100% in 18 projects. `hpack` contributes 5/51 (9.80392%); `datatyping` contributes 36/36. Several 100% projects have small denominators, retained in `projects.csv`.

The pooled figure describes the observed mutation mix; the macro mean describes the average conditional fraction among eligible project labels. Neither corrects the other or estimates performance on an unseen project. The omission range measures sensitivity to this dataset's composition; **it is not a confidence interval**. No significance test, population uncertainty estimate, paper-error claim, or novelty claim is made.

## Validation and reviewer-style assessment

The initial agent implementation passed eight risk-directed tests on Linux/Python 3.12.16. A separate AI agent also checked the source identities and recalculated the key counts and project summaries using SQLite without importing the analysis implementation. Both calculations agreed. This is an internal second-method check, not external scientific review.

The public package adds a pinned retrieval step and retrieval failure tests. Its [CI workflow](https://github.com/ingijy/reproducibility-portfolio/actions/workflows/reproduce.yml) provides the actual outcomes for the published version on each configured platform, with logs and downloadable evidence bundles. Consult those runs for current test counts and platform conclusions.

Tests address duplicate rows, project namespaces, index boundaries, missing versus malformed values, weighting, undefined fractions, changed input identity, and refusal to overwrite. The script's threshold-set calculation agrees with its minimum-index aggregation, and project-weighted counts recover the pooled result.

The supported conclusion is numerical consistency of these selected summaries plus a transparent descriptive extension. Full experimental reproduction remains outside scope. Tool construction and execution are substantially AI-assisted; this record does not certify Anatole's independent reading, execution, or confidential-review judgment.

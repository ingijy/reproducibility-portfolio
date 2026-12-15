# Bounded descriptive reanalysis protocol

Date: 2026-12-15 (Asia/Singapore).

This AI-assisted portfolio study uses authors' public measurements. Before the extension was planned, the four counts (185, 257, 291, 322 of 337) and earlier per-project counts, especially low values for hpack and hyperlink, had been seen. The plan is exploratory, not a blind experiment or preregistration.

## Question

Do four published proportions follow from the fixed data, and how does the 20-input conditional fraction vary across projects?

Source: ucsd-salad/python-pbt-eval at commit `29ef46af8d3a966118bf33890da9468c31422fa2`, file `mutation-testing/data/param_sweep_times_df.csv`. SHA-256: `466d767afe98e0addfcfd1c63f9273d624ddc6fbdb08fb6215080ba98ad8cea4`.

## Fixed analysis rules

1. Verify input identity. Reject a changed dataset; provide no hash override.
2. Preserve the `(filename, mutation)` namespace. Count all rows and statuses.
3. For Killed rows, report and exclude recognized missing discovery indices. Reject nonnumeric, nonfinite, fractional, negative, or >=500 present indices.
4. Convert zero-based indices to one-based input counts; take the minimum per project-qualified mutation.
5. Condition threshold fractions on distinct keys observed within 500 inputs. Compare the 1/20/100/350 points with 55/76/86/96 after rounding.
6. Report all project labels. If no qualifying discovery exists, record the conditional fraction as undefined, not zero.
7. At 20 inputs report the pooled fraction, equal-project mean over defined fractions, and every single-project omission. Use exact rational arithmetic before display rounding.
8. Cross-check using threshold sets and weighted project counts. Test duplicate records, reused IDs, boundaries, missing/malformed values, input corruption, and output preservation.

Different weights answer different questions. The omission range is not a confidence interval. Do not add population p-values or uncertainty intervals, select exclusions to strengthen a conclusion, or infer a paper error from heterogeneity.

## Scope and execution

Use Python's standard library. Retrieve fixed public source files once, verify identities, then perform analysis and tests offline. Do not regenerate mutants or rerun the original project campaign.

The original local plan preceded the new calculations. After a local workspace interruption, publication packaging was changed to a validated source-download step; the mathematical rules were retained. Public CI tests the published package in fresh environments.

The result is an inspectable analysis and limited reviewer-style report. Agreement does not establish personal expertise, full reproduction, official AEC review, or author endorsement. Operator names are self-reported.

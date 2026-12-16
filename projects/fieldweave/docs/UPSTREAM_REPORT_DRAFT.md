# Upstream report draft: R threshold contract mismatch

Target repository: https://github.com/harmonydata/harmony_r
Suggested title: `generate_crosswalk_table` applies threshold to signed similarity, contrary to absolute-value documentation

## Status

- Confirmed against the exact CRAN `harmonydata 0.3.3` package at runtime.
- Public issue submission attempted through the connected GitHub integration.
- GitHub returned HTTP 403: `Resource not accessible by integration`.
- No issue was created. This file preserves the ready-to-submit report.
- The integration has read access to the upstream repository but not issue-creation permission.

## Report body

The documentation for `generate_crosswalk_table()` says that `threshold` is applied to the **absolute match value**, but the implementation compares the raw signed similarity:

```r
if (j > i && similarity[[i]][[j]] > threshold) {
```

This excludes negative similarities even when their absolute magnitude exceeds the threshold.

### Reproduction

Tested against the exact CRAN source package `harmonydata 0.3.3` under R 4.4.3:

```r
library(harmonydata)

a <- create_instrument_from_list(list("A item"), instrument_name = "A")
b <- create_instrument_from_list(list("B item"), instrument_name = "B")

similarity <- list(
  list(1, -0.8),
  list(-0.8, 1)
)

result <- generate_crosswalk_table(
  list(a, b),
  similarity,
  threshold = 0.6,
  is_allow_within_instrument_matches = FALSE,
  is_enforce_one_to_one = FALSE
)

nrow(result)
# Observed: 0
```

According to the documented absolute-value threshold contract, the pair with score `-0.8` should pass a threshold of `0.6`.

The same test was executed in GitHub Actions after installing the exact CRAN 0.3.3 tarball. Runtime output confirmed:
- negative score included: FALSE
- exact positive threshold included: FALSE
- positive score above threshold included: TRUE

Runtime evidence: https://github.com/ingijy/reproducibility-portfolio/actions/runs/49760679299

### Cross-language comparison

The Python implementation constructs an absolute-similarity matrix with `np.abs(item_to_item_similarity_matrix)` before applying the threshold. It uses `>=`, whereas this R implementation uses `>`.

The negative-score discrepancy directly conflicts with the R documentation. The exact-threshold boundary is a separate parity question; the R documentation does not clearly specify whether equality should be included.

### Suggested clarification

Could you confirm whether the R implementation is intended to follow the documented absolute-value contract? If so, applying `abs()` before threshold comparison would align the implementation with its documentation. It would also be useful to document whether a score exactly equal to the threshold should be included.

This report concerns deterministic crosswalk filtering only. It does not involve the external Harmony API or model inference.

# Harmony R 0.3.3 threshold-contract discrepancy

Date inspected and runtime-tested: 2026-12-16

## Finding

The published R documentation says the crosswalk threshold is applied to the **absolute match value**. The R implementation compares the raw signed similarity against the threshold. The Python implementation constructs an absolute-similarity matrix before applying the threshold.

## Pinned source evidence

CRAN package:
- Package: `harmonydata`
- Version: `0.3.3`
- CRAN publication date in DESCRIPTION: 2026-12-12
- DESCRIPTION blob SHA: `9ae0b95d278b5d4d0cffd6b418e85a78bc2e4db8`

R source:
- File: `R/generate_crosswalk_table.R`
- Source URL: https://github.com/cran/harmonydata/blob/master/R/generate_crosswalk_table.R
- Blob SHA: `6aad52c46c3cb2d1a30fbaa917c353f9e3038cc6`
- Condition: `if (j > i && similarity[[i]][[j]] > threshold)`

R documentation:
- File: `man/generate_crosswalk_table.Rd`
- The threshold description says it is applied to the absolute match value.

Python comparison:
- Repository: https://github.com/harmonydata/harmony
- File: `src/harmony/matching/generate_crosswalk_table.py`
- Python constructs `np.abs(item_to_item_similarity_matrix)` and compares the absolute value with the threshold using `>=`.

Harmony FAQ:
https://harmonydata.ac.uk/frequently-asked-questions/
It explains that similarity values can be negative due to polarity correction and that thresholds are applied to the absolute value.

## Actual R runtime reproduction

The exact CRAN source tarball `harmonydata_0.3.3.tar.gz` was installed under R 4.4 in GitHub Actions. The test invokes the package's exported `create_instrument_from_list()` and `generate_crosswalk_table()` functions with hand-specified similarity lists. It does not call the Harmony API or embedding service.

Runtime results:
- Score -0.80, threshold 0.60: excluded.
- Score +0.60, threshold 0.60: excluded.
- Score +0.80, threshold 0.60: included.

The test passed with these observed results. This confirms the installed CRAN 0.3.3 runtime behaves as the inspected source predicts.

Workflow: https://github.com/ingijy/reproducibility-portfolio/actions/runs/49760679299
Job log showed: `CRAN harmonydata 0.3.3 runtime characterization passed.`

## Interpretation

The negative-score case directly contradicts the documented absolute-value threshold contract. The equality case is an additional Python/R boundary mismatch: R uses strict `>`, Python uses `>=`. The docs do not explicitly define equality semantics, so maintainers should clarify this boundary rather than assume one behavior is correct.

## Suggested correction

If maintainers confirm the documented contract, R should compare `abs(similarity[[i]][[j]])` against the threshold. For cross-language parity with Python, decide whether equality should be included (`>=`) and document it.

No issue or pull request has been submitted to Harmony. This is now an independently reproduced candidate defect, not an upstream-confirmed or maintainer-acknowledged defect.

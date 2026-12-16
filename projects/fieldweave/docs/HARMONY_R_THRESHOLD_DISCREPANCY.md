# Harmony R 0.3.3 threshold-contract discrepancy

Date inspected: 2026-12-16

## Finding

The published R documentation says the crosswalk threshold is applied to the **absolute match value**. The R implementation compares the raw signed similarity against the threshold.

This differs from the Python implementation, which constructs an absolute-similarity matrix before applying the threshold.

## Pinned source evidence

CRAN mirror: https://github.com/cran/harmonydata

Package metadata:
- Package: `harmonydata`
- Version: `0.3.3`
- CRAN publication date in `DESCRIPTION`: 2026-12-12
- DESCRIPTION blob SHA: `9ae0b95d278b5d4d0cffd6b418e85a78bc2e4db8`

R source:
- File: `R/generate_crosswalk_table.R`
- Source URL: https://github.com/cran/harmonydata/blob/master/R/generate_crosswalk_table.R
- Blob SHA: `6aad52c46c3cb2d1a30fbaa917c353f9e3038cc6`
- Source condition: `if (j > i && similarity[[i]][[j]] > threshold)`

R documentation:
- File: `man/generate_crosswalk_table.Rd`
- The threshold description says it is applied to the absolute match value.

Python comparison:
- Repository: https://github.com/harmonydata/harmony
- File: `src/harmony/matching/generate_crosswalk_table.py`
- Python constructs `np.abs(item_to_item_similarity_matrix)` and compares that absolute value with the threshold using `>=`.

Harmony FAQ:
https://harmonydata.ac.uk/frequently-asked-questions/
It explains that similarity values can be negative due to polarity correction and that thresholds are applied to the absolute value.

## Truth-table reproduction

Run:

```bash
python scripts/reproduce_harmony_r_threshold.py
pytest -q
```

| Signed score | Threshold | Inspected R conditional | Documented absolute-value contract / Python |
|---:|---:|---|---|
| -0.80 | 0.60 | Exclude | Include |
| -0.60 | 0.60 | Exclude | Include |
| +0.60 | 0.60 | Exclude | Include |
| +0.80 | 0.60 | Include | Include |

The exact-threshold row also demonstrates a strictness mismatch: R uses `>`, Python uses `>=`. Whether equality should be included is a contract question, but the two ports are not behaviorally identical at that boundary.

## Scope and confidence

This is a source-level discrepancy with a simple deterministic truth table. The reproduction script mirrors the inspected R conditional in Python; it is **not an R runtime test**. R is unavailable in the execution environment. Before reporting upstream, execute the CRAN package in R and confirm the public documentation and Python behavior are still the intended contract.

The negative-score case is particularly important because Harmony's own FAQ explains that negative values represent polarity-corrected relationships and that the threshold is applied to the absolute value.

## Suggested minimal correction

If maintainers confirm the documented contract, the R condition should compare `abs(similarity[[i]][[j]])` to the threshold. For cross-language parity with Python, also decide whether the boundary should be `>=` rather than `>`.

No issue or pull request has been submitted to Harmony. This is a candidate upstream report, not a maintainer-confirmed defect.

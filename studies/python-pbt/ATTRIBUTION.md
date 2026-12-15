# Attribution and source preservation

**Savitha Ravi and Michael Coblenz.** *An Empirical Evaluation of Property-Based Testing in Python*. OOPSLA 2025.

- [Paper DOI](https://doi.org/10.1145/3764068)
- [Authors' PDF](https://cseweb.ucsd.edu/~mcoblenz/assets/pdf/OOPSLA_2025_PBT.pdf)
- [Fixed source repository](https://github.com/ucsd-salad/python-pbt-eval/tree/29ef46af8d3a966118bf33890da9468c31422fa2)
- [Upstream CC BY 4.0 license](https://github.com/ucsd-salad/python-pbt-eval/blob/29ef46af8d3a966118bf33890da9468c31422fa2/LICENSE.txt)

The retrieval script preserves the following five files byte-for-byte:

| Local destination | Original location |
| --- | --- |
| data/param_sweep_times_df.csv | mutation-testing/data/param_sweep_times_df.csv |
| sources/figures.ipynb | pbt-classification/analysis/figures.ipynb |
| sources/pyproject.toml | pbt-classification/pyproject.toml |
| sources/README.md | README.md |
| sources/LICENSE.txt | LICENSE.txt |

The notebook is for source inspection and is not executed by this package. Its dependencies are unnecessary for the standard-library reanalysis. Source files and measurements remain the authors' work; their CC BY 4.0 terms remain in force. The repository-level MIT license applies to newly authored portfolio code and documentation, not to those source materials.

New AI-assisted work includes the standard-library implementation, input validation, tests, project-weight and omission analysis, and explanatory report. No upstream measurements or notebook content are changed. Neither the authors nor the conference endorse this portfolio.

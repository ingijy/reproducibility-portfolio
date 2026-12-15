# Python PBT: fixed-data reanalysis and project sensitivity

This AI-assisted public study rechecks four summaries from Savitha Ravi and Michael Coblenz's OOPSLA 2025 paper, [An Empirical Evaluation of Property-Based Testing in Python](https://doi.org/10.1145/3764068), and examines project sensitivity at 20 inputs.

The original experiments were not rerun. Executions recorded here are automated agent/CI runs, not Anatole's personal manual reproductions.

## Reproduce

Use Python 3.12 and its standard library. From this directory:

```sh
python fetch_inputs.py
python -m unittest discover -s tests -v
python analyze.py --output-dir runs/local --operator "Automated public-data check"
```

The first command downloads five files from a fixed upstream commit and validates their sizes and Git blob identities; the CSV also has a pinned SHA-256. It preserves the original license and notebook. Network access is needed only for initial retrieval. Existing matching files can be reused offline; conflicting files are never overwritten.

Analysis and tests use the retrieved CSV without network calls or external Python packages. No GPU, mutation-generation toolchain, or original project environments are required for this saved-data task. On Windows, use `py -3.12` in place of `python` if that is your Python launcher.

Use a new output directory for each analysis. A later run can use `runs/local-2`. A directory without a final `manifest.json` with `"complete": true` is incomplete. Operator labels are self-reported, not identity or skill verification.

## Results and records

The four rounded paper values match: **55%, 76%, 86%, 96%**. At 20 inputs, the pooled fraction is **257/337 = 76.26113%**; the equal-project mean across 26 eligible projects is **89.97300%**. These use different weighting and answer different descriptive questions.

Read the [report](REPORT.md), [analysis protocol](PROTOCOL.md), and [attribution](ATTRIBUTION.md). [Public CI](https://github.com/ingijy/reproducibility-portfolio/actions/workflows/reproduce.yml) runs the complete instructions on Ubuntu 24.04 and Windows 2022. A platform claim requires a successful corresponding job. Each successful run provides logs and a downloadable bundle containing retrieved sources, code, and generated results. CI artifacts have a retention limit; source pins and executable instructions remain in Git.

| Generated file | Contents |
| --- | --- |
| `SOURCE_MANIFEST.json` | Retrieved file identities, upstream commit, and source mappings |
| `results.json` | Provenance, environment, exact counts, and summaries |
| `curve.csv` | Threshold discoveries |
| `projects.csv` | All 37 project labels and defined/undefined fractions |
| `leave_one_out.csv` | Every eligible single-project omission |
| `manifest.json` | Output hashes and completion marker |

The denominator is 337 distinct project-qualified mutations with an observed discovery within 500 inputs. Eleven of 37 project labels have no qualifying discovery; their conditional fractions are undefined and are not assigned zero.

The study is an exploratory reanalysis of released data. It does not claim a complete paper reproduction, a paper defect, new scientific discovery, or an official artifact-evaluation decision.

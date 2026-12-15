# Recorded cross-platform validation

On 2026-12-15, [workflow run 49534174148](https://github.com/ingijy/reproducibility-portfolio/actions/runs/49534174148) completed successfully for source commit [ceeaecea29c62a930522ed0dd44329b3a9e24b0e](https://github.com/ingijy/reproducibility-portfolio/tree/ceeaecea29c62a930522ed0dd44329b3a9e24b0e).

| Environment | Tests | Source retrieval | Complete saved-data analysis | Primary record |
| --- | ---: | --- | --- | --- |
| Ubuntu 24.04 / Python 3.12 | 11 passed | 5 pinned files verified | Exit 0 | [Job log](https://github.com/ingijy/reproducibility-portfolio/actions/runs/49534174148/job/152505990600) |
| Windows 2022 / Python 3.12 | 11 passed | 5 pinned files verified | Exit 0 | [Job log](https://github.com/ingijy/reproducibility-portfolio/actions/runs/49534174148/job/152505990975) |

Both jobs recovered 185, 257, 291, and 322 discoveries out of 337 at the 1, 20, 100, and 350 input budgets. All four rounded percentages matched the paper. Both recorded a 20-input pooled fraction of 76.26112760%, an equal-project mean of 89.97299523% over 26 eligible projects, and a leave-one-project-out range of 73.42192691%–88.11188811%.

The eleven tests comprise eight analysis/data-integrity tests and three retrieval tests. The counts on the two platforms refer to the same test suite; they are not 22 different tests or a statistical sample.

## Preserved evidence

- [Ubuntu log excerpt](validation/run-49534174148/ubuntu-24.04.log)
- [Windows log excerpt](validation/run-49534174148/windows-2022.log)
- [Run and archive metadata](validation/run-49534174148/record.json)

These excerpts preserve the analysis-stage output from the official job-log API. Setup and artifact-upload messages are omitted. Original full logs and complete evidence bundles are available from the linked run while GitHub retains them. At verification time, archive expiration was **2027-03-15**; stored log excerpts, source pins, code, and instructions remain in this repository.

Each downloadable bundle contains retrieved source files and their license, the published study code, generated JSON/CSV results, raw command logs, and an execution record. The first retrieval requires network access; computation after retrieval is offline.

This records automated CI execution of AI-assisted code. It does not establish Anatole's personal independent execution, verify how the original authors generated their measurements, or constitute an official AEC review.

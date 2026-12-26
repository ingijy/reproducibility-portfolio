# Reproducibility portfolio

[![Public-data checks](https://github.com/ingijy/reproducibility-portfolio/actions/workflows/reproduce.yml/badge.svg)](https://github.com/ingijy/reproducibility-portfolio/actions/workflows/reproduce.yml)

Public work by **Anatole Zhou** on software testing, HAR replay, and research reproducibility.

Implementation, analysis, and documentation use substantial AI assistance. AI-executed checks are identified explicitly and are not presented as Anatole's personal manual reproductions.

## Repository map

- [Public repository ecosystem review](docs/REPOSITORY_ECOSYSTEM_REVIEW.md): project roles, cross-repository gaps, evidence standards, and prioritized improvements.

## Start here

- [Hangzhou waterworks, 1804](studies/hangzhou-1804/README.md) — a Chinese reading guide, 13-column donation ledger and offline checks for silver, cash and printed variants.
- [Python property-based testing study](studies/python-pbt/README.md): exact inputs, commands, and a bounded public-data reanalysis.
- [Reviewer-style report](studies/python-pbt/REPORT.md): claim, method, results, interpretation, and limitations.
- [Evidence register](EVIDENCE.md): upstream decisions and recorded validation.
- [Recorded Windows and Linux validation](VALIDATION.md): 11 tests passed on each OS, with preserved log excerpts.
- [Public verification runs](https://github.com/ingijy/reproducibility-portfolio/actions/workflows/reproduce.yml): fresh Windows and Linux checks, logs, and downloadable evidence bundles. A platform is verified only when its corresponding job succeeds.

## Upstream contributions

| Work | Contribution | External evidence |
| --- | --- | --- |
| playwright-advanced-har | Opt-in round-robin selection among tied HAR matches. | [PR #143](https://github.com/NoamGaash/playwright-advanced-har/pull/143), merged and included in [v1.5.0](https://github.com/NoamGaash/playwright-advanced-har/releases/tag/v1.5.0). |
| playwright-advanced-har | Match identical nonempty POST bodies before attempting JSON parsing. | [PR #144](https://github.com/NoamGaash/playwright-advanced-har/pull/144), merged and included in v1.5.0. |
| pywrkr | Explain skipped unsupported ws, wss, and ftp entries during HAR processing. | [PR #401](https://github.com/kurok/pywrkr/pull/401), merged and included in [v3.0.0](https://github.com/kurok/pywrkr/releases/tag/v3.0.0). This is diagnostic support, not WebSocket replay. |
| HAR Replay Check | Offline analysis of replay risks under explicitly modeled matching behavior. | [Released tool](https://github.com/ingijy/har-replay-check/releases/tag/v0.2.0), with source, examples, and public CI. |

## Research exercise

The Python PBT study recovers four published rounded percentages from a pinned dataset: **55%, 76%, 86%, and 96%**. A descriptive extension compares the pooled 20-input fraction (**76.26113%**) with an equal-project average (**89.97300%** across 26 eligible projects), and reports every single-project omission.

These summaries answer different questions. Their difference is not a correction to the paper, and the omission range is not a confidence interval. The [report](studies/python-pbt/REPORT.md) explains the conditional denominator, missing values, and exploratory scope.

## Evidence standard

Maintainer merges establish adoption of particular changes. Automated checks establish behavior under their recorded conditions. This public-data study checks calculations from released measurements; it does not regenerate the original experiment campaign or certify independent human reviewing skill.

New portfolio code and documentation use the [MIT license](LICENSE). Downloaded authors' materials retain their upstream **CC BY 4.0** license and attribution. No committee membership, official artifact badge, or author endorsement is claimed.


## Engineering creation: FieldWeave

An AI-assisted, local-first reporting QA prototype. The installable [v0.6.0 package](projects/fieldweave/package/README.md) adds source-cited numeric subset checks using Decimal arithmetic, alongside evidence-linked extraction and explicit crosswalk audits. It does not claim validated semantic matching or product-market fit.

- [Project overview and reproduction](projects/fieldweave/README.md)
- [Competitive source audit and Harmony one-to-one finding](projects/fieldweave/COMPETITIVE_AUDIT.md)
- [Validation record and limitations](projects/fieldweave/VALIDATION.md) — includes the 40-test v0.6.0 CI run and wheel digest.
- [Exhaustive finite-check result](projects/fieldweave/benchmarks/harmony_one_to_one_exhaustive.json)
- [Reproduction scripts](projects/fieldweave/scripts/)

The Harmony result is an isolated reproduction of selection bookkeeping at a pinned upstream commit, not a full-package execution or maintainer-confirmed defect. The proposed patch is not submitted upstream. See the project report for the exact scope and outstanding verification.

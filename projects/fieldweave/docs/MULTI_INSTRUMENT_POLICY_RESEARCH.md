# Multi-instrument crosswalk semantics: evidence review

Date: 2026-12-16

## Question

Does Harmony's `is_enforce_one_to_one=True` mean global endpoint uniqueness, one-to-one per instrument pair, or something else? This matters because Python and R implementations track lower-index and higher-index endpoints in separate sets. With three or more instruments, one question may be reused across those roles.

## Published research evidence

McElroy et al. (2024), *Using natural language processing to facilitate the harmonisation of mental health questionnaires: a validation study using real-world data*, BMC Psychiatry 24:530:
- Article: https://link.springer.com/article/10.1186/s12888-024-05954-2
- DOI: https://doi.org/10.1186/s12888-024-05954-2

The study describes 39 questions from five instruments and computes all 741 unordered item pairs (39 × 38 / 2). It represents questions as graph nodes and pairwise similarities as edges. The authors report that useful edge selection required manual constraints and caution that semantic similarity does not guarantee psychometric equivalence.

This establishes that the research workflow is graph-based and not inherently a global one-to-one assignment problem. It does not itself define the optional export flag's semantics.

## Product documentation

- How Harmony works: https://harmonydata.ac.uk/nlp-semantic-text-matching/how-does-harmony-work/
- FAQ: https://harmonydata.ac.uk/frequently-asked-questions/

Harmony's public explanation says each item is compared with items in other questionnaires and linked as graph edges. The FAQ says users choose thresholds and may need different thresholds for cross-language matching. This supports pairwise candidate comparison, not a universal global one-to-one constraint.

## Independent harmonisation guidance

Cross-Cultural Survey Guidelines, Data Harmonization:
https://ccsg.isr.umich.edu/chapters/data-harmonization/

The guidance recommends choosing a harmonisation strategy appropriate to the objective, considering both variable and survey levels, validating with domain experts, making transformations reversible, and documenting the process.

## Python source inspection

Repository: https://github.com/harmonydata/harmony
Pinned commit: `7a621e1cfec0e7e08044a2301466ae22388da7f5`
File: `src/harmony/matching/generate_crosswalk_table.py`
Blob SHA: `74981421abcdfe6c3eefeaac701b33c6565a0321`

The flag docstring says it forces all variables in the crosswalk table to be matched with exactly one other variable. The implementation tracks lower-index endpoints in `is_used_x` and higher-index endpoints in `is_used_y`. Because endpoint orientation follows global question index, a question can be the higher-index endpoint in one selected pair and the lower-index endpoint in another. The two role-specific sets do not prevent cross-role reuse.

The inspected upstream tests cover a two-instrument one-to-one case and a two-instrument many-to-one case, but no three-instrument endpoint-reuse case.

## R port inspection

CRAN mirror: https://github.com/cran/harmonydata
File: `R/generate_crosswalk_table.R`

The CRAN package mirror inspected was `harmonydata 0.3.3` (published 2026-12-12). Its `R/generate_crosswalk_table.R` source blob SHA is `6aad52c46c3cb2d1a30fbaa917c353f9e3038cc6`. The R port uses `used_question1` and `used_question2` with the same role-specific structure. The source-level pattern therefore appears in both ports. This is not independent confirmation of impact. R was not executed because it is unavailable in the environment. A separate [R threshold-contract discrepancy report](HARMONY_R_THRESHOLD_DISCREPANCY.md) records another Python/R behavioral difference.

## Interpretation

1. The general harmonisation workflow is graph-based; global one-to-one is not a universal property of the domain.
2. The optional flag wording is most naturally read as global endpoint uniqueness, but maintainers should confirm whether the intended scope is global or per instrument pair.
3. Python and R share a candidate bookkeeping issue for three-or-more-instrument inputs if the flag means global uniqueness.
4. Finite synthetic enumeration does not estimate real-world defect frequency.

## FieldWeave design decision

FieldWeave exposes three explicit policies:
- `global-one-to-one`: each instrument-scoped variable appears in at most one pair overall.
- `per-instrument-pair`: a variable may appear once against each counterpart instrument; instrument IDs are required.
- `many-to-many`: endpoint reuse is allowed.

This avoids silently imposing one interpretation on every use case.

## What would settle the ambiguity

Ask maintainers to confirm the flag contract with a three-instrument example: may an item in instrument B match one item in A and another in C? Until confirmed, do not submit a patch that chooses global or pairwise semantics.

## References

- McElroy et al. (2024). BMC Psychiatry 24:530. https://doi.org/10.1186/s12888-024-05954-2
- Harmony FAQ. https://harmonydata.ac.uk/frequently-asked-questions/
- Harmony explanation. https://harmonydata.ac.uk/nlp-semantic-text-matching/how-does-harmony-work/
- Cross-Cultural Survey Guidelines. https://ccsg.isr.umich.edu/chapters/data-harmonization/

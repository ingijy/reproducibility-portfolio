# Competitive audit: Harmony crosswalk one-to-one bookkeeping

Date: 2026-12-16

## Competitive boundary

Harmony is an established open-source questionnaire harmonisation project. Its repository documents PDF, Excel, Word, TXT and Google Forms ingestion, multilingual embedding-based similarity, polarity-aware comparisons, and crosswalk generation. FieldWeave should not compete as another generic questionnaire matcher. Its narrower intended role is local, evidence-linked crosswalk quality assurance.

Primary source: https://github.com/harmonydata/harmony

## Source inspected

Repository: https://github.com/harmonydata/harmony
Commit: `7a621e1cfec0e7e08044a2301466ae22388da7f5`
File: `src/harmony/matching/generate_crosswalk_table.py`
File blob SHA: `74981421abcdfe6c3eefeaac701b33c6565a0321`

The function documents `is_enforce_one_to_one=True` as enforcing one-to-one matching. Its greedy loop sorts all upper-triangle question pairs by absolute similarity. It records used lower-index endpoints in `is_used_x` and used higher-index endpoints in `is_used_y`. Because endpoint orientation is based on global question index rather than a fixed source/target partition, the same question can appear as the higher-index endpoint in one selected pair and the lower-index endpoint in another. The two role-specific sets do not prevent that cross-role reuse.

The implementation only updates these sets when `is_enforce_one_to_one` is true. Same-instrument pairs are skipped before marking endpoints used. The counterexample therefore requires a cross-instrument graph in which a question participates in edges on both index sides, which naturally arises when comparing three or more instruments.

## Minimal reproduction

Run `python scripts/reproduce_harmony_one_to_one.py`.

For three questions A, B, C, use a symmetric matrix with A-B=0.95, B-C=0.90, A-C=0.80. The inspected bookkeeping selects A-B and B-C, reusing B. A single global used-endpoint set selects only A-B and preserves endpoint uniqueness.

This script isolates the selection bookkeeping. It does not import or execute Harmony's complete package, parser, model, or API.

## Exhaustive finite check

Run `python scripts/exhaustive_harmony_one_to_one.py`.

The script enumerates every strict ordering of distinct edge weights for complete undirected graphs with 3 and 4 nodes:

| Nodes | Edge-weight orderings | Current role-specific-set violations | Global-set control violations |
|---:|---:|---:|---:|
| 3 | 6 | 4 (66.67%) | 0 |
| 4 | 720 | 440 (61.11%) | 0 |

These proportions describe only this deliberately bounded synthetic ordering space. They are not estimates of real-world defect frequency, usage prevalence, or impact.

## Proposed correction

Replace the two role-specific sets with one set of used question indices, checking and recording both endpoints in that set. The minimal patch is in `patches/harmony-one-to-one-fix.patch`.

A global-set greedy algorithm enforces endpoint uniqueness, but does not prove a maximum-weight matching. The patch therefore addresses the documented endpoint-reuse invariant only; it does not claim optimal assignment.

## Verification still required

- Execute the full Harmony package and upstream test suite at the pinned commit.
- Confirm with maintainers whether one-to-one is intended globally across all instruments or per instrument pair.
- Check how ties and within-instrument matching interact with the intended policy.
- Test a fix against representative real instrument collections.
- Do not submit the patch until the semantic contract is confirmed.

No issue or pull request has been submitted to Harmony. This is a candidate finding for independent review, not an upstream-confirmed defect.

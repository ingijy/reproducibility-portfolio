# Competitive audit: Harmony crosswalk one-to-one bookkeeping

Date: 2026-12-16

## Competitive boundary

Harmony is an established open-source questionnaire harmonisation project. Its repository documents PDF, Excel, Word, TXT and Google Forms ingestion, multilingual embedding-based similarity, polarity-aware comparisons, and crosswalk generation. FieldWeave should not compete as another generic questionnaire matcher. Its narrower hypothesis is local crosswalk quality assurance and evidence provenance.

Primary source: https://github.com/harmonydata/harmony

## Source inspected

Repository: https://github.com/harmonydata/harmony
Commit: `7a621e1cfec0e7e08044a2301466ae22388da7f5`
File: `src/harmony/matching/generate_crosswalk_table.py`
File blob SHA: `74981421abcdfe6c3eefeaac701b33c6565a0321`

The function documents `is_enforce_one_to_one=True` as forcing all variables in the crosswalk table to be matched with exactly one other variable. Its greedy loop sorts all upper-triangle question pairs by absolute similarity. It records used lower-index endpoints in `is_used_x` and used higher-index endpoints in `is_used_y`. Because endpoint orientation follows global question index, one question can be the higher-index endpoint in one selected pair and the lower-index endpoint in another. The role-specific sets do not prevent cross-role reuse.

The upstream tests include a two-instrument many-to-one case and a two-instrument one-to-one case. They do not include a three-instrument endpoint-reuse case. With exactly two instruments, every cross-instrument edge has consistent index orientation, so the two role-specific sets happen to enforce endpoint uniqueness. The failure requires at least three instruments (or a setting allowing within-instrument matches).

## Minimal reproduction

Run `python scripts/reproduce_harmony_one_to_one.py`.

For three questions A, B, C, use A-B=0.95, B-C=0.90, A-C=0.80. The inspected bookkeeping selects A-B and B-C, reusing B. A single global used-endpoint set selects only A-B and preserves endpoint uniqueness.

This script isolates the selection bookkeeping. It does not import or execute Harmony's complete package.

## Exhaustive finite check

Run `python scripts/exhaustive_harmony_one_to_one.py`.

The script enumerates every strict ordering of distinct edge weights for complete undirected graphs with 3 and 4 nodes:

| Nodes | Edge-weight orderings | Current role-specific-set violations | Global-set control violations |
|---:|---:|---:|---:|
| 3 | 6 | 4 (66.67%) | 0 |
| 4 | 720 | 440 (61.11%) | 0 |

These proportions describe only this bounded synthetic ordering space. They are not estimates of real-world defect frequency or impact. Equal-weight ties are not included in this enumeration.

## Important semantic qualification

The source documentation describes a variable being matched to exactly one other variable, which suggests global endpoint uniqueness. However, a multi-instrument harmonisation workflow might instead intend each variable to match once *per instrument pair*, allowing a shared instrument's item to map separately into two other instruments. The current implementation's role-specific sets do not clearly implement either policy in the multi-instrument case.

FieldWeave now exposes three explicit audit policies:
- `global-one-to-one`: each variable may appear in only one pair overall.
- `per-instrument-pair`: each variable may appear once for each counterpart instrument; requires instrument ID columns.
- `many-to-many`: endpoint reuse is allowed.

This prevents FieldWeave from silently treating one interpretation as universally correct. The intended Harmony semantics still require maintainer confirmation.

## Proposed correction

If Harmony confirms global one-to-one semantics, replace the two role-specific sets with one set of used question indices. The minimal patch is in `patches/harmony-one-to-one-fix.patch`.

A global-set greedy algorithm enforces endpoint uniqueness, but does not prove a maximum-weight matching. The patch addresses only endpoint reuse, not assignment optimality.

## Verification still required

- Execute the full Harmony package and upstream test suite at the pinned commit.
- Confirm with maintainers whether one-to-one is global across all instruments or per instrument pair.
- Test ties, within-instrument matching, and representative real instrument collections.
- Do not submit the patch until the semantic contract is confirmed.

No issue or pull request has been submitted to Harmony. This remains a candidate finding for independent review, not an upstream-confirmed defect.

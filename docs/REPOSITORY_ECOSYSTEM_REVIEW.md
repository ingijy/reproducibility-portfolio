# Public repository ecosystem review

**Review date:** 2026-12-16  
**Scope:** Public repositories and public-facing project records owned by `ingijy` that were directly relevant to research reproducibility, developer tools, AI evaluation, and open-source contributions. This is a documentation and architecture review, not a full source-code security audit.

## Executive assessment

The strongest common thread is **independent verification of claims made by software, agents, benchmarks, and build artifacts**. The projects are more coherent than their separate repository names suggest:

- `browser-agent-eval` tests whether an agent's actions leave an environment in a requested state.
- `har-replay-check` investigates whether recorded HTTP fixtures can reproduce expected response selection and whether missing recording evidence makes a replay inconclusive.
- `wheel-deps-diff` checks whether platform wheels from one release expose inconsistent dependency metadata before a universal lock is created.
- `reproducibility-portfolio` preserves bounded research reanalysis, validation evidence, and selected engineering work.
- `ingijy` is the public identity and discovery layer.
- `vwc-research` is a separate computational mathematics direction and should remain distinct unless a concrete shared verification method emerges.

This is a credible technical theme. The main weakness is not a lack of projects; it is the risk that visitors see several small tools without a clear map of the underlying research program, the maturity of each result, and the next independently verifiable milestone.

## Repository-by-repository findings

| Repository | Current role and positive evidence | Main gap / risk | Recommended next step |
| --- | --- | --- | --- |
| [reproducibility-portfolio](https://github.com/ingijy/reproducibility-portfolio) | Strong evidence-first structure: evidence register, validation records, public Windows/Linux workflow, research report, and FieldWeave validation/limitations. It explicitly separates recovered published values from exploratory reanalysis. | It is simultaneously a research portfolio, an upstream contribution record, and a product showcase. Navigation can become harder as projects accumulate. | Keep this as the public evidence index. Add a concise project map and a status/maturity convention; keep detailed experiments in their project directories. |
| [browser-agent-eval](https://github.com/ingijy/browser-agent-eval) | The independent final-state verifier, retained negative controls, trajectory records, and explicit non-claims are valuable. A real model failure is preserved rather than hidden. | Four fixed synthetic tasks do not support broad agent-capability or model-ranking claims. The README correctly notes that the scripted baseline and LLM agent have different affordances. | Prioritize held-out task design and interface parity before adding models or publishing aggregate success rates. Report task-level failures and verifier coverage. |
| [har-replay-check](https://github.com/ingijy/har-replay-check) | Clear offline boundary, reproducible examples, explicit missing-evidence semantics, pinned Playwright behavior, and a browser integration check. The README distinguishes the pinned 71-file sample from a population error rate. | The study models a bounded slice of Playwright non-navigation matching. Users may overgeneralize results to arbitrary HAR consumers or live browser behavior. | Make the compatibility matrix and model boundary prominent; add new engines only with pinned versions and conformance fixtures. Seek independent user trials before broadening claims. |
| [wheel-deps-diff](https://github.com/ingijy/wheel-deps-diff) | Useful narrow pre-release check; offline local mode; explicit target profiles, JSON output, failure codes, and a real published ecCodes case. It explains why metadata agreement is not proof of runtime compatibility. | Marker sampling cannot establish full resolver/install correctness; README already identifies omitted dependency and missing wheel-job blind spots. | Focus next on integration evidence from maintainers: trial results, false-positive examples, and real release-pipeline adoption. Avoid expanding into a general dependency resolver. |
| [ingijy](https://github.com/ingijy/ingijy) | Coherent positioning around checking whether technical claims hold; selected projects and merged upstream contributions are visible. | Visitors must follow several links to understand which outputs are released tools, research, or adopted upstream changes. | Keep the short profile, but link to one canonical public project map and retain precise adoption language. |
| [vwc-research](https://github.com/ingijy/vwc-research) | A separate mathematics research stream with computational certificates and Lean-oriented verification, as described in the public profile. | It is not part of the software-verification product line and should not be forced into one narrative. | Maintain a distinct mathematical research entry with conjecture provenance, proof status, machine-check instructions, and independent-review status. |

## Cross-repository recommendations

### P0 — Preserve one source of truth for claims

Use the portfolio's evidence register as the public index for externally checkable claims. Each entry should link to the canonical repository artifact and record:

- claim and scope;
- source/version/commit;
- exact reproduction command and environment;
- raw result or downloadable evidence;
- independent-check status;
- upstream status (not proposed, proposed, merged, released, or adopted);
- known limitations and next falsification test.

Do not duplicate changing numerical results across profile, portfolio, and tool READMEs. Keep a short summary in each README and link to the canonical record.

### P0 — Keep maturity and external validation explicit

Use a small, consistent vocabulary across project pages:

1. **Prototype** — implementation exists; practical demand or robustness is not established.
2. **Reproduced** — a specified result was reproduced under a pinned scope.
3. **Independently checked** — a separate implementation, reviewer, or external party checked the result; identify which.
4. **Upstream accepted** — a maintainer merged the specific contribution.
5. **Adopted in practice** — a named external workflow or release uses it, with evidence.

A passing CI run is evidence of the tests that ran, not independent review or adoption. An internal AI cross-check is not external independent validation.

### P1 — Establish a consistent reproducibility contract

For every executable research result, make the following easy to find: immutable source commit, dependency lock or exact versions, input checksums, one-command reproduction, expected outputs, negative control, and a machine-readable result summary. Where data cannot be redistributed, document acquisition steps and a checksum without publishing restricted data.

### P1 — Improve evaluation validity before scale

For Browser Agent Eval, align the action space and information available to the baseline and model agent before comparing their performance. Add held-out tasks and verifier mutation/negative controls. Keep synthetic benchmark results separate from real-world task performance.

For HAR Replay Check and Wheel Deps Diff, prioritize externally contributed trial cases and independently reproduced failures over feature count. These tools have clear boundaries; preserving those boundaries is a strength.

### P2 — Reduce navigation and maintenance duplication

Keep each tool's own installation, usage, changelog, tests, and release instructions in its repository. Use the portfolio for research narratives and cross-project evidence, and the profile for discovery only. Avoid copying full technical documentation between repositories.

## Recommended execution order

1. Publish and maintain a single public project map (this document) and link it from the portfolio entry point.
2. Add a concise evidence/maturity status to new portfolio entries; do not retroactively relabel historical work without checking its source records.
3. For Browser Agent Eval, design a small held-out set and equalize baseline/model affordances before any comparative claim.
4. For HAR Replay Check, pursue a small number of independent conformance trials against the pinned supported engine before adding compatibility targets.
5. For Wheel Deps Diff, collect real maintainer trial feedback and record whether the check changed a release decision.
6. Keep the mathematical research stream separate and make its proof/certificate verification status independently navigable.

## Audit method and limitations

This review read the public-facing README and available project metadata for the repositories above, plus the portfolio's maintenance instructions. It did not inspect every source file, run every test suite, perform dependency vulnerability scanning, or verify all current upstream PR/release states. The technical observations above are therefore scoped to the published documentation and described evidence, not a claim that every implementation is defect-free.

Private research archives and private project workspaces are intentionally excluded from this public document. They should be reviewed separately under their own preservation, privacy, and publication rules. No private research data, unpublished findings, credentials, or personal application records belong in this public index.

## Change log

- 2026-12-16: Initial public-facing ecosystem review prepared with AI assistance from the current repository documentation. No source-code behavior or scientific result was changed.

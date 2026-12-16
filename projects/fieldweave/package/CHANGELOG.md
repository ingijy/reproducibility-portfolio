# Changelog

## 0.6.0

- Add source-cited numeric subset constraints for aligned reporting observations.
- Use Decimal comparisons, unit checks, duplicate detection, and missing-counterpart warnings.
- Add CDC PM-9 <= PM-8 examples and CLI.

## 0.5.0

- Add source-grounded counting-basis semantics, including mixed-context indicators.
- Add explicit review of externally proposed field pairs independent of lexical candidate retrieval.
- Parse coded CDC PM indicators and component-level counting rules from PDFs.
- Add a read-only adapter for EPA's multi-sheet, label-first P2 grant workbook.
- Add reproducible probes for official public templates with pinned SHA-256 evidence.

## 0.4.1

- Fix empty crosswalk CSV handling under the per-instrument-pair policy when the required instrument ID columns are present in the header.
- Add regression coverage for the empty-input case.

## 0.4.0

- Publish the complete installable local package source.
- Require explicit global-one-to-one, per-instrument-pair, or many-to-many audit policy.
- Add instrument-scoped endpoint identity validation.
- Return non-zero CLI status for error-severity audit findings.
- Include sample forms, tests, and reproducible scripts.

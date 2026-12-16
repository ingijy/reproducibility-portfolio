# Changelog

## 0.4.1

- Fix empty crosswalk CSV handling under the per-instrument-pair policy when the required instrument ID columns are present in the header.
- Add regression coverage for the empty-input case.

## 0.4.0

- Publish the complete installable local package source.
- Require explicit global-one-to-one, per-instrument-pair, or many-to-many audit policy.
- Add instrument-scoped endpoint identity validation.
- Return non-zero CLI status for error-severity audit findings.
- Include sample forms, tests, and reproducible scripts.

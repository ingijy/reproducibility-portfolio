# Numeric reporting constraints: CDC PM-9 <= PM-8

## Source-backed invariant

CDC PS23-0011 Performance Measures Guidance v2.0 states that PM-9 is a subset of PM-8 and cannot exceed PM-8. PM-8 counts unique people receiving sexual health services; PM-9 counts people receiving specified biomedical HIV/STI prevention services.

Source: https://www.reginfo.gov/public/do/DownloadDocument?objectID=159669401 (page 9).

This is an explicit numeric relationship between two reportable measures. It is not a semantic similarity judgment.

## Input schema

CSV observations require:
- `metric_id`: stable indicator code, e.g. PM-8.
- `period`: exact reporting period, e.g. 2026-Q1.
- `group_key`: exact disaggregation scope, e.g. all or age=18-24|gender=female.
- `value`: finite non-negative number.
- `unit`: comparable unit, e.g. people.

A subset value is compared only with a superset value that has the same period and group key. Units must match. Decimal arithmetic is used to avoid binary floating-point boundary errors.

Missing counterpart observations are warnings, not assumed zeros. A missing subset record is not automatically treated as a zero count.

## Run

```bash
fieldweave audit-values examples/cdc_observations_valid.csv \
  --rules examples/cdc_subset_rules.json --out audit-valid

fieldweave audit-values examples/cdc_observations_invalid.csv \
  --rules examples/cdc_subset_rules.json --out audit-invalid
```

The second example should return a non-zero exit code because PM-9 exceeds PM-8. Both commands write audit.json and audit.csv without modifying the source data.

## Boundaries

The rule is only valid for aligned metric, period, group, and unit definitions. It must not be applied across different periods or disaggregation groups. This initial implementation supports explicit subset rules only; it does not infer relationships between indicators, estimate missing values, or calculate ratios automatically.

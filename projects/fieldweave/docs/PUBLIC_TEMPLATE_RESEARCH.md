# Public grant-reporting template investigation

Date: 2026-12-16
Status: initial evidence-backed problem investigation; live-template download probe is automated in CI.

## Why this is a real workflow

Public agencies publish fixed reporting workbooks and performance-measure guidance. Recipients must preserve the structure of some workbooks because the agency imports them into aggregation systems. For example, EPA says its grant-reporting Excel workbooks are designed to tabulate required outcomes and should not be modified beyond adding requested information.

Source: https://www.epa.gov/p2/grant-reporting

CDC's performance-measure guidance states that measures have definitions, data elements such as numerators and denominators, units, stratifications, applicable recipients, reporting mechanisms, and reporting frequency. It also explicitly recognizes overlap between funding streams and directs recipients to pay attention to the precise requirements of each award.

Source: https://www.reginfo.gov/public/do/DownloadDocument?objectID=159669401

MCC's Indicator Tracking Table guidance requires indicator metadata to match the approved Monitoring and Evaluation Plan exactly; changes to indicator information in the tracking table must first be made through a formal plan revision. Required metadata include indicator code, results statement, level, name, unit, optional disaggregations, primary data source, responsible party, reporting frequency, classification, baseline, yearly targets, and end target.

Source: https://www.mcc.gov/resources/doc/guidance-on-the-indicator-tracking-table/

Grants.gov's performance-measure field rules distinguish raw-number measures from ratio measures. A ratio requires both numerator and denominator; the numerator cannot exceed the denominator; the denominator represents the universe; and percentage is calculated from numerator divided by denominator.

Source: https://www.grants.gov/forms/form-items-description/fid/573

## A confirmed semantic mismatch example from CDC

CDC PS23-0011 Performance Measures Guidance v2.0 (2024-10-01) contains a concrete distinction:

- PM-8 counts **unique people** receiving any sexual health service in the reporting period. It includes people tested, screened, diagnosed, treated, or linked to care. See page 8.
- PM-12 counts people tested for HIV and STIs, but explicitly says that for multiple tests and diagnoses for the same infection, the person is counted each time they are tested and diagnosed in the reporting period. See page 10.
- PM-9 counts people receiving one or more prescriptions for specified prevention services and must be a subset that cannot exceed PM-8. See page 9.

Source PDF: https://www.reginfo.gov/public/do/DownloadDocument?objectID=159669401

PM-8 and PM-12 have highly similar surface descriptions, but their counting bases differ: unique people versus repeated test events. Treating them as equivalent would make totals incomparable. PM-9 adds a separate subset invariant, not merely a lexical similarity relation.

This is a much stronger engineering challenge than synthetic synonym pairs because the distinction is explicitly stated by the funder in the authoritative measure definitions.

## FieldWeave change in this iteration

The Field record now carries an optional counting_basis. The parser can obtain it from an explicit counting_basis or counting_rule column, and it can conservatively recognize a small number of clear phrases:
- unique people / distinct individuals / once per person -> unique_people
- count a person each time, multiple tests per person, number of tests/visits/sessions -> events

Comparison reports a conflict when both sides have an explicit and contradictory counting basis. Unknown is left unknown; the tool does not guess.

Regression tests use the published PM-8 and PM-12 definitions. They assert that the mismatch is surfaced, and that missing counting semantics do not trigger a fabricated conflict.

## Current limitations and research gaps

1. The CDC semantic regression currently uses source-derived text supplied to the comparison engine. It does not yet prove the PDF extractor can reliably recover PM-8 and PM-12 from the original multi-page guidance document.
2. The first live EPA probe downloaded the official FY24-25 workbook (733,623 bytes; SHA-256 94c41d7198f90632ee2c09f813ae44f1485f8cac4ae2c60d96dac1928b67619c), but the generic table parser extracted zero fields. This exposed a real format gap: EPA uses label-first cells and 80 interlinked worksheets, not a conventional header row.
3. A dedicated read-only adapter now recognizes the EPA workbook's Aggregate Results sheet and first Facility tab, retaining cell locators and extracting measure labels. The regression test models this structure. The next live CI probe will verify the adapter against the actual downloaded workbook.
4. The original CDC-hosted blank PPMR PDF endpoint returned HTTP 403 from GitHub Actions. The probe now uses the official CDC PS23-0011 performance-measure guidance PDF hosted through Reginfo, which includes the authoritative definitions used by the semantic benchmark.
3. The generic Field model does not yet represent numerator, denominator, universe/population, disaggregation, data source, responsible party, target, or subset constraints as first-class typed fields.
4. The subset invariant PM-9 <= PM-8 is documented but not yet implemented as a reusable cross-row validation rule.
5. The CDC guidance includes sensitive demographic categories. The probe downloads blank forms only; no client-level data is collected or processed.

## Immediate validation goals

- Measure extraction coverage on the current EPA workbook and CDC blank PPMR form.
- Preserve sheet/cell or page/table/row locators.
- Identify missed indicator rows and false extractions.
- Compare extracted text to authoritative guidance, not just synthetic fixtures.
- Add explicit numerator/denominator and subset-rule support only after defining a schema that does not silently conflate different counting universes.
- Keep source templates immutable and export a separate audit report.

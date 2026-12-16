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
- PM-12's symptom-status and anatomic-site stratification refers to the **number of tests** and says to count a person each time they are tested for multiple tests/diagnoses of the same infection. See page 10.
- PM-12's Table B4b, however, refers to the **number of unique persons tested** in the same reporting period and says to count a person once for multiple diagnoses of the same infection. See page 10.
- PM-9 counts people receiving one or more prescriptions for specified prevention services and must be a subset that cannot exceed PM-8. See page 9.

Source PDF: https://www.reginfo.gov/public/do/DownloadDocument?objectID=159669401

The deeper finding is that PM-12 itself is not a single counting basis: its stratified test counts and its Table B4b summary use different counting units. A single label-level property would erase this distinction. FieldWeave now represents the aggregate PM-12 definition as context-dependent and extracts the two named components separately. PM-8's unique-person total can be compared with PM-12's event-count component only with an explicit counting-basis conflict; it shares a counting basis with PM-12 Table B4b, but that does not prove the measures are equivalent. PM-9 adds a separate subset invariant, not merely a lexical similarity relation.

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
3. A dedicated read-only adapter then extracted 40 candidate fields from the Aggregate Results and first Facility sheet, retaining cell locators. The initial extraction exposed false positives and context contamination (e.g., an unrelated "$" cell made "Annual Reductions" look like currency); filters and unit parsing were tightened and regression tests added.
4. The first CDC PDF probe extracted 25 fields but missed the coded PM-8 and PM-12 measure blocks. The PDF parser now recognizes PM-coded indicators, carries their guidance text, and separately extracts PM-12's test-count and unique-person subcomponents. A new live CI assertion checks those exact fields and counting bases.
5. The original CDC-hosted blank PPMR PDF endpoint returned HTTP 403 from GitHub Actions. The probe uses the official CDC PS23-0011 performance-measure guidance PDF hosted through Reginfo, which contains the authoritative definitions used by the semantic benchmark.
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


## Live source extraction results (2026-12-16)

GitHub Actions downloaded and parsed the exact public files. The run passed all assertions: https://github.com/ingijy/reproducibility-portfolio/actions/runs/49771470948

**EPA FY24-25 P2 Template 1**
- 733,623 bytes; SHA-256: `94c41d7198f90632ee2c09f813ae44f1485f8cac4ae2c60d96dac1928b67619c`.
- 80 worksheets.
- FieldWeave extracted 22 entries across Aggregate Results and the first Facility tab, representing 14 distinct measure labels.
- Verified output measure labels for number of facilities, water use, and hazardous material input; required-noise checks found no section/instruction/total-row false positives.
- Source locators include `Aggregate Results!C29`, `Aggregate Results!C31`, and `Facility 1!B26`.

**CDC PS23-0011 Performance Measures Guidance v2.0**
- 509,101 bytes; SHA-256: `f0a033b7ec2238209a1c4c745a8330daa7b0adc2d3ae1b8164bfb4be52841686`.
- 12 pages; FieldWeave emitted 40 text candidates, including some table-of-contents and section-heading noise.
- PM-8 extracted from page 9 with `unique_people` counting basis.
- PM-12 extracted from page 11 with `mixed_context` counting basis.
- The PM-12 symptom/anatomic-site component was separately extracted as `events`.
- The PM-12 Table B4b component was separately extracted as `unique_people`.

This is now live extraction evidence, not merely a source-transcribed unit test. It still does not establish full-document extraction precision or recall; only the required indicator/component assertions are currently checked. The exact hashes, locators, and results are preserved in [public_template_probe_2026-12-16.json](../package/benchmarks/public_template_probe_2026-12-16.json).

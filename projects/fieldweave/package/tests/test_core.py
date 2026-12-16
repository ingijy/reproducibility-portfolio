from pathlib import Path

from fieldweave.core import Field, compare, load_fields, write_outputs

ROOT = Path(__file__).parents[1]


def test_csv_import_and_locations():
    fields = load_fields(ROOT / "examples/funder_a.csv")
    assert len(fields) == 3
    assert fields[0].locator == "row 2"
    assert fields[0].unit == "people"
    assert fields[0].period == "quarterly"


def test_overlap_suggestions_are_never_auto_merged():
    left = load_fields(ROOT / "examples/funder_a.csv")
    right = load_fields(ROOT / "examples/funder_b.csv")
    pairs = compare(left, right)
    assert len(pairs) == 5
    assert any("unit differs" in " ".join(pair["conflicts"]) for pair in pairs)
    assert all(pair["automatic_merge"] is False for pair in pairs)
    assert any("period differs" in " ".join(pair["conflicts"]) for pair in pairs)


def test_unrelated_fields_do_not_match_at_default_threshold():
    left = [Field("a", "row 1", "Number of people served")]
    right = [Field("b", "row 1", "Kilowatt hours consumed by refrigeration equipment")]
    assert compare(left, right) == []


def test_empty_inputs_write_valid_outputs(tmp_path):
    write_outputs([], [], [], tmp_path)
    assert (tmp_path / "matches.csv").read_text(encoding="utf-8-sig").startswith("left_key")
    assert "Candidate pairs: 0" in (tmp_path / "report.html").read_text(encoding="utf-8")


def test_html_escapes_untrusted_labels(tmp_path):
    left = [Field("a", "row 1", "<script>alert(1)</script>")]
    right = [Field("b", "row 1", "<script>alert(1)</script>")]
    write_outputs(left, right, compare(left, right), tmp_path)
    html = (tmp_path / "report.html").read_text(encoding="utf-8")
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_xlsx_import_all_sheets_and_provenance(tmp_path):
    from openpyxl import Workbook
    path = tmp_path / "template.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Quarterly"
    sheet.append(["Question", "Definition", "Options"])
    sheet.append(["People served", "Unique clients during the quarter", "Count"])
    second = workbook.create_sheet("Annual")
    second.append(["label", "description"])
    second.append(["People served", "Unique clients for the full year"])
    workbook.save(path)
    fields = load_fields(path)
    assert len(fields) == 2
    assert fields[0].locator == "Quarterly!row 2"
    assert fields[1].period == "annual"


def test_docx_import_paragraph_and_table(tmp_path):
    from docx import Document
    path = tmp_path / "template.docx"
    document = Document()
    document.add_paragraph("How many participants completed the program?")
    table = document.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Number of referrals"
    table.rows[0].cells[1].text = "Total referrals this quarter"
    document.save(path)
    fields = load_fields(path)
    assert len(fields) == 2
    assert fields[0].locator == "paragraph 1"
    assert fields[1].locator == "table 1, row 1"


def test_pdf_import_page_locator_and_alphanumeric_ids(tmp_path):
    import pymupdf as fitz
    path = tmp_path / "template.pdf"
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "A1. What is your employment status?\nB7a. Have you received services?")
    document.save(path)
    document.close()
    fields = load_fields(path)
    assert len(fields) == 2
    assert all(field.locator.startswith("page 1") for field in fields)
    assert fields[0].label.startswith("A1.")


def test_unsupported_file_fails_explicitly(tmp_path):
    import pytest
    path = tmp_path / "input.bin"
    path.write_bytes(b"not a form")
    with pytest.raises(ValueError, match="Unsupported file type"):
        load_fields(path)


def test_semantic_contradictions_are_flagged():
    cases = [
        ("Number of clients referred", "Number of clients served", "service action"),
        ("People enrolled in program", "People completing program", "program stage"),
        ("Average income", "Total income", "statistic"),
        ("Children served", "Adults served", "population"),
        ("Number of referrals received", "Number of referrals made", "referral direction"),
        ("Training hours delivered", "Training sessions delivered", "training measure"),
    ]
    for left, right, expected in cases:
        pairs = compare([Field("a", "row 1", left)], [Field("b", "row 1", right)])
        assert pairs
        assert any(expected in conflict for conflict in pairs[0]["conflicts"])
        assert pairs[0]["suggestion"] == "review_conflict"
        assert pairs[0]["automatic_merge"] is False


def test_aliases_recover_clear_lexical_misses_without_claiming_probability():
    pairs = compare(
        [Field("a", "row 1", "Number of people served")],
        [Field("b", "row 1", "Count of individuals receiving services")],
    )
    assert len(pairs) == 1
    assert pairs[0]["lexical_score"] > 0
    assert pairs[0]["automatic_merge"] is False


def test_percent_and_currency_symbols_are_detected():
    from fieldweave.core import _metadata
    assert _metadata("Employment rate (%)", "", "")[0] == "percent"
    assert _metadata("Total grant amount ($)", "", "")[0] == "currency"


def test_pdf_form_stage_metadata_blocks_direct_equivalence(tmp_path):
    import pymupdf as fitz
    def make_form(path, stage):
        document = fitz.open()
        page = document.new_page()
        page.insert_text((72, 72), f"Age: ADULT (18+)\nRespondent: CLIENT\nAssessment: {stage.upper()}\nA2. My mental health is fine most days.")
        document.save(path)
        document.close()
    baseline = tmp_path / "baseline.pdf"
    annual = tmp_path / "annual.pdf"
    make_form(baseline, "baseline")
    make_form(annual, "annual")
    left = next(field for field in load_fields(baseline) if "mental health" in field.label)
    right = next(field for field in load_fields(annual) if "mental health" in field.label)
    assert left.assessment_stage == "baseline"
    assert right.assessment_stage == "annual"
    pairs = compare([left], [right])
    assert any("assessment stage differs" in conflict for conflict in pairs[0]["conflicts"])


def test_cdc_pm8_and_pm12_have_different_and_mixed_counting_scopes():
    # Source: CDC PS23-0011 Performance Measures Guidance v2.0, pages 8-11.
    # PM-8 counts unique people receiving any sexual health service.
    # PM-12 contains both a repeat-test event count and a unique-person summary table.
    pm8 = Field(
        "CDC PS23-0011", "PM-8", "Number of persons provided sexual health services",
        context="Count total and disaggregated UNIQUE people who received ANY sexual health services at the clinic in the specified reporting period.",
    )
    pm12 = Field(
        "CDC PS23-0011", "PM-12", "Number of persons tested for HIV and STIs",
        context=("For multiple tests and diagnoses for the same infection, count the person each time they are tested "
                 "and diagnosed in the same reporting period. Table B4b refers to the number of unique persons tested; "
                 "for multiple diagnosis for the same infection, count the person once in the reporting period."),
    )
    pm12_events = Field(
        "CDC PS23-0011", "PM-12 symptom/anatomic-site component",
        "PM-12 stratification by symptom status and anatomic site",
        context=("Stratification by symptom status and anatomic sites refers to the number of tests. "
                 "For multiple tests and diagnoses for the same infection, count the person each time they are tested."),
    )
    pm12_unique = Field(
        "CDC PS23-0011", "PM-12 Table B4b component",
        "PM-12 Table B4b unique persons tested and diagnosed",
        context=("This table refers to the number of unique persons tested in the same reporting period. "
                 "For multiple diagnoses for the same infection, count the person once in the reporting period."),
    )
    from fieldweave.core import review_pairs
    assert compare([pm8], [pm12]) == []
    assert pm8.counting_basis == "unique_people"
    assert pm12.counting_basis == "mixed_context"
    assert pm12_events.counting_basis == "events"
    assert pm12_unique.counting_basis == "unique_people"

    aggregate_review = review_pairs([(pm8, pm12)])[0]
    assert any("context-dependent" in item for item in aggregate_review["conflicts"])

    event_review = review_pairs([(pm8, pm12_events)])[0]
    assert any("counting basis differs" in item for item in event_review["conflicts"])

    unique_review = review_pairs([(pm8, pm12_unique)])[0]
    assert not any("counting basis" in item for item in unique_review["conflicts"])
    assert all(item["automatic_merge"] is False for item in
               (aggregate_review, event_review, unique_review))


def test_counting_basis_unknown_is_not_guessed():
    left = Field("a", "PM-1", "Number of people served")
    right = Field("b", "PM-2", "Number of people tested")
    pairs = compare([left], [right], threshold=0.20)
    assert pairs
    assert left.counting_basis == ""
    assert right.counting_basis == ""
    assert not any("counting basis differs" in item for item in pairs[0]["conflicts"])


def test_counting_basis_can_be_explicit_in_csv(tmp_path):
    from fieldweave.core import load_fields
    source = tmp_path / "metrics.csv"
    source.write_text(
        "label,definition,counting_basis\n"
        "People served,Unique people who received a service,unique_people\n"
        "Tests conducted,Count each test event,events\n",
        encoding="utf-8",
    )
    fields = load_fields(source)
    assert [field.counting_basis for field in fields] == ["unique_people", "events"]


def test_epa_p2_label_first_multi_sheet_workbook_extraction(tmp_path):
    from openpyxl import Workbook
    from fieldweave.core import load_fields
    path = tmp_path / "epa-shaped.xlsx"
    workbook = Workbook()
    aggregate = workbook.active
    aggregate.title = "Aggregate Results"
    aggregate["C29"] = "Number of business facilities provided technical assistance."
    aggregate["C31"] = "Percentage of business facilities provided technical assistance that the grantee follows up with."
    aggregate["D12"] = "One-time Cost to Implement ($)"
    aggregate["E12"] = "Annual Savings from P2 Action ($)"
    aggregate["F12"] = "Hazardous Material Input (lbs)"
    aggregate["G12"] = "Water Pollution (lbs) Select header for help"
    facility = workbook.create_sheet("Facility 1")
    facility["A26"] = "Recommended P2 Actions"
    facility["B26"] = "One-time Cost to Implement ($)"
    facility["F26"] = "Hazardous Material Input (lbs)"
    workbook.create_sheet("Facility 2")
    workbook.save(path)
    fields = load_fields(path)
    labels = {field.label for field in fields}
    assert "Number of business facilities provided technical assistance." in labels
    assert "Hazardous Material Input (lbs)" in labels
    assert "Water Pollution (lbs)" in labels
    assert not any("Select header for help" in field.label for field in fields)
    assert any(field.locator == "Aggregate Results!C29" for field in fields)
    assert any(field.unit == "pounds" for field in fields)
    assert not any(field.label in {
        "Facility Information (Only business facilities)",
        "TOTAL IMPLEMENTED",
        "TOTAL IMPLEMENTED 2025",
    } for field in fields)
    savings = next(field for field in fields if field.label == "Annual Savings from P2 Action ($)")
    assert savings.unit == "currency"


def test_environmental_reporting_units_are_preserved():
    from fieldweave.core import _metadata
    assert _metadata("Hazardous Material Input (lbs)", "", "")[0] == "pounds"
    assert _metadata("Water Use (gallons)", "", "")[0] == "gallons"
    assert _metadata("MTCO2e Emissions (metric tons)", "", "")[0] == "tons_co2e"


def test_pdf_pm_codes_skip_table_of_contents_and_keep_guidance_context(tmp_path):
    import pymupdf as fitz
    path = tmp_path / "cdc-guidance.pdf"
    document = fitz.open()
    toc = document.new_page()
    toc.insert_text((72, 72), "Table of Contents\nPM-8. Number of persons provided services .... 8")
    detail = document.new_page()
    detail.insert_text((72, 72), "PM-8. Number of persons provided sexual health services\nGuidance\nCount UNIQUE people who received any sexual health service in the reporting period.")
    document.save(path)
    document.close()
    from fieldweave.core import load_fields
    fields = load_fields(path)
    pm8 = [field for field in fields if field.label.startswith("PM-8.")]
    assert len(pm8) == 1
    assert pm8[0].locator == "page 2, PM-8"
    assert pm8[0].counting_basis == "unique_people"

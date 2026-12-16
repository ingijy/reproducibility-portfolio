"""Probe current, public agency grant-reporting templates.

Downloads only blank official templates, records source metadata and SHA-256,
and reports what FieldWeave's current extractors can and cannot recover.
No personal or completed grant data is requested or downloaded.
"""
from __future__ import annotations

import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import load_workbook
from fieldweave.core import load_fields

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public-template-probe"
OUT.mkdir(exist_ok=True)

SOURCES = [
    {
        "id": "epa-p2-template-1-fy24-25",
        "kind": "xlsx",
        "url": "https://www.epa.gov/system/files/documents/2024-06/template_1_fy2425-funded_p2grantee_facility-level_reporting_ta_visits.xlsx",
        "publisher": "US Environmental Protection Agency",
        "description": "FY24-25 Pollution Prevention grant facility-level reporting workbook.",
    },
    {
        "id": "cdc-ps23-0011-performance-measures-guidance",
        "kind": "pdf",
        "url": "https://www.reginfo.gov/public/do/DownloadDocument?objectID=159669401",
        "publisher": "US Centers for Disease Control and Prevention / OMB information collection",
        "description": "CDC PS23-0011 Performance Measures Guidance v2.0, including explicit indicator definitions and counting rules.",
    },
]


def download(source: dict) -> dict:
    path = OUT / f"{source['id']}.{source['kind']}"
    request = urllib.request.Request(
        source["url"],
        headers={"User-Agent": "FieldWeave-public-template-evaluation/0.1 (research; blank public forms only)"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = response.read()
        status = getattr(response, "status", None)
        last_modified = response.headers.get("Last-Modified")
        content_type = response.headers.get("Content-Type")
    path.write_bytes(payload)
    return {
        **source,
        "local_file": path.name,
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "http_status": status,
        "content_type": content_type,
        "last_modified": last_modified,
    }


def inspect_xlsx(path: Path) -> dict:
    workbook = load_workbook(path, read_only=True, data_only=True)
    sheets = []
    for sheet in workbook.worksheets:
        rows = []
        for row in sheet.iter_rows(min_row=1, max_row=12, values_only=True):
            values = [str(value).strip()[:180] for value in row if value is not None and str(value).strip()]
            if values:
                rows.append(values[:12])
        sheets.append({"name": sheet.title, "max_row": sheet.max_row, "max_column": sheet.max_column,
                       "first_rows": rows})
    workbook.close()
    return {"sheet_count": len(sheets), "sheets": sheets}


def inspect_pdf(path: Path) -> dict:
    import pymupdf as fitz
    document = fitz.open(path)
    pages = []
    for index, page in enumerate(document):
        text = page.get_text("text")
        pages.append({"page": index + 1, "chars": len(text), "preview": text[:1200]})
    metadata = dict(document.metadata or {})
    document.close()
    return {"page_count": len(pages), "metadata": metadata, "pages": pages}


def main() -> None:
    manifest = {
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "official blank EPA reporting workbook and public CDC indicator guidance; no completed reports or personal data",
        "sources": [],
    }
    for source in SOURCES:
        record = download(source)
        path = OUT / record["local_file"]
        if source["kind"] == "xlsx":
            record["structure"] = inspect_xlsx(path)
        else:
            record["structure"] = inspect_pdf(path)
        try:
            extracted = load_fields(path)
            record["fieldweave_extraction"] = {
                "field_count": len(extracted),
                "first_fields": [
                    {"label": field.label, "locator": field.locator, "unit": field.unit,
                     "period": field.period, "counting_basis": field.counting_basis}
                    for field in extracted[:30]
                ],
            }
        except Exception as exc:
            record["fieldweave_extraction"] = {"error": f"{type(exc).__name__}: {exc}"}
        extracted_fields = load_fields(path)
        if source["id"] == "epa-p2-template-1-fy24-25":
            labels = [field.label.lower() for field in extracted_fields]
            required = ("number of business facilities", "water use", "hazardous material input")
            missing = [term for term in required if not any(term in label for label in labels)]
            forbidden = ("facility information", "total implemented", "list each p2 recommendation")
            noise = [label for label in labels if any(term in label for term in forbidden)]
            record["validation"] = {"required_measure_terms_found": not missing,
                                    "missing_measure_terms": missing, "false_positive_labels": noise}
            if missing or noise:
                raise AssertionError(f"EPA P2 extraction validation failed: {record['validation']}")
        elif source["id"] == "cdc-ps23-0011-performance-measures-guidance":
            by_locator = {field.locator: field for field in extracted_fields}
            pm8_candidates = [field for field in extracted_fields if field.label.startswith("PM-8.")]
            pm12_candidates = [field for field in extracted_fields if field.label.startswith("PM-12.")]
            pm8 = next((field for field in pm8_candidates if field.counting_basis), pm8_candidates[0] if pm8_candidates else None)
            pm12 = next((field for field in pm12_candidates if field.counting_basis), pm12_candidates[0] if pm12_candidates else None)
            pm12_events = next((field for field in extracted_fields if "PM-12 symptom/anatomic-site component" in field.locator), None)
            pm12_unique = next((field for field in extracted_fields if "PM-12 Table B4b component" in field.locator), None)
            record["validation"] = {
                "pm8_found": pm8 is not None,
                "pm12_found": pm12 is not None,
                "pm8_counting_basis": pm8.counting_basis if pm8 else None,
                "pm12_counting_basis": pm12.counting_basis if pm12 else None,
                "pm8_candidates": [{"locator": f.locator, "basis": f.counting_basis, "context": f.context[:250]} for f in pm8_candidates],
                "pm12_candidates": [{"locator": f.locator, "basis": f.counting_basis, "context": f.context[:250]} for f in pm12_candidates],
                "pm12_event_component": pm12_events.counting_basis if pm12_events else None,
                "pm12_unique_component": pm12_unique.counting_basis if pm12_unique else None,
            }
            print(json.dumps({"source_id": source["id"], "validation": record["validation"]}, ensure_ascii=False))
            if not pm8 or not pm12 or not pm12_events or not pm12_unique:
                raise AssertionError(f"CDC indicator extraction incomplete: {record['validation']}")
            if pm8.counting_basis != "unique_people" or pm12.counting_basis != "mixed_context":
                raise AssertionError(f"CDC aggregate counting semantics mismatch: {record['validation']}")
            if pm12_events.counting_basis != "events" or pm12_unique.counting_basis != "unique_people":
                raise AssertionError(f"CDC component counting semantics mismatch: {record['validation']}")
        manifest["sources"].append(record)
        print(json.dumps({
            "source_id": record["id"],
            "bytes": record["bytes"],
            "sha256": record["sha256"],
            "fieldweave_extraction": record["fieldweave_extraction"],
        }, ensure_ascii=False))
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

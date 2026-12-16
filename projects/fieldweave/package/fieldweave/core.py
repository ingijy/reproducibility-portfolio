from __future__ import annotations

import csv
import json
import re
import unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Field:
    source: str
    locator: str
    label: str
    context: str = ""
    unit: str = ""
    period: str = ""
    options: str = ""
    assessment_stage: str = ""
    respondent: str = ""
    age_group: str = ""
    counting_basis: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "counting_basis",
            _counting_basis(self.label, self.context, self.options, self.counting_basis),
        )

    @property
    def key(self) -> str:
        return f"{Path(self.source).name}:{self.locator}"


def _clean(value: object) -> str:
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub(r"[^\w\s%$.-]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _metadata(label: str, context: str, options: str) -> tuple[str, str]:
    text = f"{label} {context} {options}".lower()
    unit = ""
    period = ""
    unit_rules = [
        (r"(?:\bpercent(?:age)?\b|%)", "percent"),
        (r"(?:\bdollars?\b|\busd\b|\$)", "currency"),
        (r"\b(hours?|hrs?)\b", "hours"),
        (r"\b(days?)\b", "days"),
        (r"\b(lbs?|pounds?)\b", "pounds"),
        (r"\b(gallons?|gal)\b", "gallons"),
        (r"\b(mtco2e|metric tons? of co2e)\b", "tons_co2e"),
        (r"\b(metric tons?|tons?)\b", "tons"),
        (r"\b(people|persons|individuals|clients|participants)\b", "people"),
        (r"\b(times|visits|sessions|encounters)\b", "count"),
    ]
    for pattern, value in unit_rules:
        if re.search(pattern, text):
            unit = value
            break
    period_rules = [
        (r"\b(per|each|every)\s+week|weekly\b", "weekly"),
        (r"\b(per|each|every)\s+month|monthly\b", "monthly"),
        (r"\b(per|each|every)\s+quarter|quarterly\b|\bduring the quarter\b|\breporting quarter\b", "quarterly"),
        (r"\b(per|each|every)\s+year|annually|annual\b|\bfull year\b", "annual"),
        (r"\b(cumulative|to date|year to date|ytd)\b", "cumulative"),
    ]
    for pattern, value in period_rules:
        if re.search(pattern, text):
            period = value
            break
    return unit, period


def _counting_basis(label: str, context: str, options: str, explicit: str = "") -> str:
    if explicit.strip():
        return _norm(explicit)
    text = f"{label} {context} {options}".lower()
    unique_patterns = (
        r"\bunique\s+(?:people|persons|individuals|clients|patients)\b",
        r"\bdistinct\s+(?:people|persons|individuals|clients|patients)\b",
        r"\bcount each (?:person|individual|client|patient) once\b",
        r"\bonce per (?:person|individual|client|patient)\b",
        r"\beach (?:person|individual|client|patient) (?:is )?counted once\b",
    )
    event_patterns = (
        r"\bcount (?:the )?(?:person|individual|client|patient) each time\b",
        r"\beach time (?:they|a person|the person) (?:are )?(?:tested|screened|seen|served)\b",
        r"\bmultiple (?:tests|visits|encounters|services)\b.{0,100}\bsame (?:person|individual|client|patient)\b",
        r"\bnumber of (?:tests|visits|encounters|sessions)\b",
        r"\bper (?:test|visit|encounter|session)\b",
    )
    has_unique = any(re.search(pattern, text) for pattern in unique_patterns)
    has_events = any(re.search(pattern, text) for pattern in event_patterns)
    if has_unique and has_events:
        return "mixed_context"
    if has_unique:
        return "unique_people"
    if has_events:
        return "events"
    return ""


def _field(source: Path, locator: str, label: str, context: str = "", options: str = "",
           assessment_stage: str = "", respondent: str = "", age_group: str = "",
           counting_basis: str = "") -> Field | None:
    label = _clean(label)
    label = re.sub(r"\\s+Select header for help$", "", label, flags=re.I)
    context = _clean(context)
    options = _clean(options)
    if not label or len(label) < 3 or len(label) > 500:
        return None
    unit, period = _metadata(label, context, options)
    basis = _counting_basis(label, context, options, counting_basis)
    return Field(source.name, locator, label, context, unit, period, options,
                 assessment_stage, respondent, age_group, basis)


def _document_metadata(text: str) -> tuple[str, str, str]:
    """Extract explicit form-level cohort/stage labels; never infer missing values."""
    stage_match = re.search(r"\bAssessment\s*:\s*(BASELINE|ANNUAL|REASSESSMENT)\b", text, re.I)
    respondent_match = re.search(r"\bRespondent\s*:\s*(CLIENT|CAREGIVER)\b", text, re.I)
    age_match = re.search(r"\bAge\s*:\s*(ADULT|YOUTH|CHILD)(?:\s*\(([^)]+)\))?", text, re.I)
    stage = stage_match.group(1).lower() if stage_match else ""
    respondent = respondent_match.group(1).lower() if respondent_match else ""
    age_group = ""
    if age_match:
        age_group = age_match.group(1).lower()
        if age_match.group(2):
            age_group += " " + age_match.group(2).lower().replace(" ", "")
    return stage, respondent, age_group



def _is_metric_label(value: str) -> bool:
    text = _norm(value)
    if len(text) < 12 or len(text) > 260:
        return False
    excluded = ("how to use", "enter data", "fill in", "example", "automatically", "template", "grant recipient",
                "contact name", "phone number", "email address", "date of follow", "facility name", "facility contact",
                "facility information", "list each p2 recommendation", "include updated", "total implemented",
                "annual reductions")
    if any(term in text for term in excluded):
        return False
    metric_terms = (
        "number of", "percentage of", "percent of", "total number", "total amount", "total savings", "annual savings", "one-time cost",
        "hazardous", "air emissions", "water pollution", "water use", "mtco2e", "business facilities",
        "amount of", "rate of", "annual reduction", "annual reductions", "annual emission", "annual water",
    )
    return any(term in text for term in metric_terms)


def load_fields(path: str | Path) -> list[Field]:
    path = Path(path)
    suffix = path.suffix.lower()
    fields: list[Field] = []
    if suffix == ".csv":
        with path.open(newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        for i, row in enumerate(rows, 2):
            low = {str(k).strip().lower(): _clean(v) for k, v in row.items() if k}
            label = next((low[k] for k in ("label", "question", "field", "indicator", "name") if low.get(k)), "")
            if not label:
                continue
            context = " ".join(low.get(k, "") for k in ("definition", "description", "notes", "instructions"))
            options = low.get("options", low.get("response_options", ""))
            fields.append(_field(path, f"row {i}", label, context, options,
                                 low.get("assessment_stage", ""), low.get("respondent", ""), low.get("age_group", ""),
                                 low.get("counting_basis", low.get("counting_rule", ""))))
    elif suffix in (".xlsx", ".xlsm"):
        from openpyxl import load_workbook
        from openpyxl.utils import get_column_letter
        wb = load_workbook(path, read_only=True, data_only=True)
        facility_sheets = [name for name in wb.sheetnames if re.fullmatch(r"Facility \d+", name)]
        if "Aggregate Results" in wb.sheetnames and facility_sheets:
            selected = [wb["Aggregate Results"], wb[facility_sheets[0]]]
            for ws in selected:
                for row_num, row in enumerate(ws.iter_rows(values_only=True), 1):
                    row_text = [_clean(value) for value in row]
                    for column_index, value in enumerate(row, 1):
                        label = _clean(value)
                        if not label or not _is_metric_label(label):
                            continue
                        # In this layout, adjacent cells are different measures/units;
                        # do not concatenate them as if they defined this label.
                        context = ""
                        locator = f"{ws.title}!{get_column_letter(column_index)}{row_num}"
                        item = _field(path, locator, label, context)
                        if item:
                            fields.append(item)
        else:
            for ws in wb.worksheets:
                rows = ws.iter_rows(values_only=True)
                header = next(rows, None)
                if not header:
                    continue
                names = [_clean(x).lower() for x in header]
                for row_num, row in enumerate(rows, 2):
                    data = {names[i]: _clean(row[i]) for i in range(min(len(names), len(row))) if names[i]}
                    label = next((data[k] for k in ("label", "question", "field", "indicator", "name") if data.get(k)), "")
                    if not label:
                        continue
                    context = " ".join(data.get(k, "") for k in ("definition", "description", "notes", "instructions"))
                    options = data.get("options", data.get("response_options", ""))
                    fields.append(_field(path, f"{ws.title}!row {row_num}", label, context, options,
                                         data.get("assessment_stage", ""), data.get("respondent", ""), data.get("age_group", ""),
                                         data.get("counting_basis", data.get("counting_rule", ""))))
        wb.close()
    elif suffix == ".pdf":
        import pymupdf as fitz
        doc = fitz.open(path)
        full_text = "\n".join(page.get_text("text") for page in doc)
        assessment_stage, respondent, age_group = _document_metadata(full_text)
        question_prefix = re.compile(r"^(?:\d+(?:\.\d+)*[.)]?|[A-Z]\d+[a-z]?[.)]?|[A-Z][.)]|[a-z][.)])\s+")
        measure_code = re.compile(r"^(PM-\d+[A-Za-z]?)[.)]?\s*(.*)$", re.I)
        for page_no, page in enumerate(doc, 1):
            lines = [x.strip() for x in page.get_text("text").splitlines() if x.strip()]
            page_text = " ".join(lines)
            is_table_of_contents = "table of contents" in page_text.lower()
            for i, line in enumerate(lines):
                measure_match = measure_code.match(line)
                if measure_match:
                    if is_table_of_contents:
                        continue
                    code, description = measure_match.group(1), measure_match.group(2).strip()
                    next_index = i + 1
                    if not description and next_index < len(lines):
                        description = lines[next_index]
                        next_index += 1
                    block = []
                    for following in lines[next_index:]:
                        if measure_code.match(following) or following.strip().lower() == "measure":
                            break
                        block.append(following)
                        if len(block) >= 60:
                            break
                    label = f"{code}. {description}".strip()
                    context = " ".join(block)
                    item = _field(path, f"page {page_no}, {code}", label, context,
                                  assessment_stage=assessment_stage, respondent=respondent, age_group=age_group)
                    if item:
                        fields.append(item)
                    continue
                if line.endswith(("?", ":")) or question_prefix.match(line):
                    context = " ".join(lines[max(0, i - 1):min(len(lines), i + 2)]).replace(line, "")
                    item = _field(path, f"page {page_no}, line {i + 1}", line, context,
                                  assessment_stage=assessment_stage, respondent=respondent, age_group=age_group)
                    if item:
                        fields.append(item)

            # Some official guidance defines multiple counting units inside one
            # measure. Preserve these component-level definitions separately.
            if "PM-12" in page_text:
                for i, line in enumerate(lines):
                    normalized = _norm(line)
                    if "stratfication by symptom status" in normalized or "stratification by symptom status" in normalized:
                        block = " ".join(lines[i:min(len(lines), i + 8)])
                        item = _field(path, f"page {page_no}, PM-12 symptom/anatomic-site component",
                                      "PM-12 stratification by symptom status and anatomic site", block,
                                      assessment_stage=assessment_stage, respondent=respondent, age_group=age_group)
                        if item:
                            fields.append(item)
                    if "persons tested and diagnosed for stis and hiv" in normalized and "table b4b" in normalized:
                        block = " ".join(lines[i:min(len(lines), i + 5)])
                        item = _field(path, f"page {page_no}, PM-12 Table B4b component",
                                      "PM-12 Table B4b unique persons tested and diagnosed", block,
                                      assessment_stage=assessment_stage, respondent=respondent, age_group=age_group)
                        if item:
                            fields.append(item)

            try:
                tables = page.find_tables().tables
            except Exception:
                tables = []
            for table_no, table in enumerate(tables, 1):
                for row_no, row in enumerate(table.extract(), 1):
                    cells = [_clean(cell) for cell in row if _clean(cell)]
                    candidates = [cell for cell in cells if len(cell) >= 12 and not re.fullmatch(r"(?:item|question|statement|yes|no|n/?a)", cell, re.I)]
                    if not candidates:
                        continue
                    label = candidates[0]
                    context = " ".join(cell for cell in cells if cell != label)
                    item = _field(path, f"page {page_no}, table {table_no}, row {row_no}", label, context,
                                  assessment_stage=assessment_stage, respondent=respondent, age_group=age_group)
                    if item:
                        fields.append(item)
        doc.close()
    elif suffix == ".docx":
        from docx import Document
        doc = Document(path)
        for i, para in enumerate(doc.paragraphs, 1):
            text = _clean(para.text)
            if text.endswith(("?", ":")) or re.match(r"^(\d+[.)]|[A-Z][.)])\s+", text):
                item = _field(path, f"paragraph {i}", text)
                if item:
                    fields.append(item)
        for t, table in enumerate(doc.tables, 1):
            for r, row in enumerate(table.rows, 1):
                cells = [_clean(c.text) for c in row.cells]
                if cells and cells[0]:
                    item = _field(path, f"table {t}, row {r}", cells[0], " ".join(cells[1:]))
                    if item:
                        fields.append(item)
    else:
        raise ValueError(f"Unsupported file type: {suffix}. Supported: CSV, XLSX, PDF, DOCX")

    seen = set()
    result = []
    for field in fields:
        key = (_norm(field.label), field.locator)
        if key not in seen:
            seen.add(key)
            result.append(field)
    return result


def _tokens(s: str) -> set[str]:
    stop = {"the", "a", "an", "of", "for", "to", "in", "on", "and", "or", "is", "are", "was", "were",
            "how", "many", "what", "your", "please", "report"}
    return {x for x in _norm(s).split() if x not in stop and len(x) > 1}


_ALIASES = {
    "individuals": "people", "persons": "people", "participants": "people",
    "families": "households", "distinct": "unique", "share": "percentage", "proportion": "percentage",
    "mean": "average", "avg": "average", "count": "number",
    "workshops": "sessions", "encounters": "visits", "provided": "made", "conducted": "delivered",
    "assisted": "served", "obtained": "got", "employment": "employed", "completers": "completed",
}


def _canonical_tokens(s: str) -> set[str]:
    return {_ALIASES.get(token, token) for token in _tokens(s)}


def _semantic_conflicts(a: Field, b: Field) -> list[str]:
    """Conservative contradictions in indicator meaning; never infer equivalence."""
    text_a = _norm(f"{a.label} {a.context} {a.options}")
    text_b = _norm(f"{b.label} {b.context} {b.options}")
    conflicts: list[str] = []
    pairs = [
        ("population", ((r"\b(children|child|pediatric)\b", "children"), (r"\b(adults?|adult)\b", "adults"))),
        ("referral direction", ((r"\b(received|incoming)\b", "received"), (r"\b(made|provided|outgoing)\b", "made"))),
        ("case status", ((r"\b(opened|opened cases|initiated)\b", "opened"), (r"\b(closed|resolved)\b", "closed"))),
        ("program stage", ((r"\b(enrolled|enrollment|registered)\b", "enrolled"), (r"\b(completed|completers|completing|graduated)\b", "completed"))),
        ("training measure", ((r"\b(hours?|duration)\b", "hours"), (r"\b(sessions?|workshops?)\b", "sessions"))),
        ("statistic", ((r"\b(average|mean)\b", "average"), (r"\b(maximum|max|highest)\b", "maximum"),
                       (r"\b(minimum|min|lowest)\b", "minimum"), (r"\b(total|number|count)\b", "count"))),
        ("distinctness", ((r"\b(unique|distinct)\b", "unique"), (r"\b(total|all)\b", "all"))),
        ("measure type", ((r"\b(percent|percentage|share|proportion|rate)\b", "percentage"),
                          (r"\b(number|count|total)\b", "count"))),
        ("service action", ((r"\b(served|assisted)\b", "served"), (r"\b(referred|referrals?)\b", "referred"))),
        ("training entity", ((r"\b(staff|employees|people|participants)\b", "people"),
                             (r"\b(sessions?|workshops?|hours?)\b", "training_activity"))),
        ("incident entity", ((r"\b(incidents?)\b", "incident"), (r"\b(reports?)\b", "report"))),
    ]
    if re.search(r"\bincident reports?\b", text_b) and re.search(r"\bnumber of incidents?\b", text_a):
        conflicts.append("counted entity differs: incidents vs incident reports")
    elif re.search(r"\bincident reports?\b", text_a) and re.search(r"\bnumber of incidents?\b", text_b):
        conflicts.append("counted entity differs: incident reports vs incidents")
    if re.search(r"\bstaff trained\b", text_a) and re.search(r"\btraining sessions?\b", text_b):
        conflicts.append("counted entity differs: trained staff vs training sessions")
    elif re.search(r"\btraining sessions?\b", text_a) and re.search(r"\bstaff trained\b", text_b):
        conflicts.append("counted entity differs: training sessions vs trained staff")

    for name, alternatives in pairs:
        found_a = {tag for pattern, tag in alternatives if re.search(pattern, text_a)}
        found_b = {tag for pattern, tag in alternatives if re.search(pattern, text_b)}
        if len(found_a) == 1 and len(found_b) == 1 and found_a != found_b:
            conflicts.append(f"{name} differs: {next(iter(found_a))} vs {next(iter(found_b))}")
    return conflicts


def _similarity(a: Field, b: Field) -> float:
    ta = _canonical_tokens(a.label + " " + a.context)
    tb = _canonical_tokens(b.label + " " + b.context)
    if not ta or not tb:
        return 0.0
    jaccard = len(ta & tb) / len(ta | tb)
    containment = len(ta & tb) / min(len(ta), len(tb))
    score = 0.65 * jaccard + 0.35 * containment
    if _norm(a.label) == _norm(b.label):
        score = max(score, 1.0)
    return round(score, 4)


def _comparison_record(a: Field, b: Field) -> dict:
    score = _similarity(a, b)
    conflicts = []
    if a.unit and b.unit and a.unit != b.unit:
        conflicts.append(f"unit differs: {a.unit} vs {b.unit}")
    if a.period and b.period and a.period != b.period:
        conflicts.append(f"period differs: {a.period} vs {b.period}")
    conflicts.extend(_semantic_conflicts(a, b))
    if a.counting_basis and b.counting_basis and a.counting_basis != b.counting_basis:
        if "mixed_context" in (a.counting_basis, b.counting_basis):
            conflicts.append("counting basis is context-dependent within a source; review component-level definitions")
        else:
            conflicts.append(f"counting basis differs: {a.counting_basis} vs {b.counting_basis}")
    for dimension, left_value, right_value in (
        ("assessment stage", a.assessment_stage, b.assessment_stage),
        ("respondent", a.respondent, b.respondent),
        ("age group", a.age_group, b.age_group),
    ):
        if left_value and right_value and _norm(left_value) != _norm(right_value):
            conflicts.append(f"{dimension} differs: {left_value} vs {right_value}")
    if conflicts:
        decision = "review_conflict"
    elif score >= 0.72:
        decision = "likely_overlap_review_required"
    else:
        decision = "possible_overlap_review_required"
    return {
        "left_key": a.key, "left_label": a.label, "left_locator": a.locator,
        "right_key": b.key, "right_label": b.label, "right_locator": b.locator,
        "lexical_score": score, "unit_left": a.unit, "unit_right": b.unit,
        "period_left": a.period, "period_right": b.period,
        "assessment_stage_left": a.assessment_stage, "assessment_stage_right": b.assessment_stage,
        "respondent_left": a.respondent, "respondent_right": b.respondent,
        "age_group_left": a.age_group, "age_group_right": b.age_group,
        "counting_basis_left": a.counting_basis, "counting_basis_right": b.counting_basis,
        "conflicts": conflicts, "suggestion": decision, "automatic_merge": False,
    }


def review_pairs(pairs: Iterable[tuple[Field, Field]]) -> list[dict]:
    """Audit explicitly supplied candidate pairs, regardless of lexical similarity.

    Use this when another tool, a person, or an existing crosswalk has already
    proposed a mapping. It checks semantic metadata conflicts without inventing
    a candidate-retrieval threshold.
    """
    results = [_comparison_record(left, right) for left, right in pairs]
    return sorted(results, key=lambda x: (-x["lexical_score"], x["left_key"], x["right_key"]))


def compare(left: Iterable[Field], right: Iterable[Field], threshold: float = 0.30) -> list[dict]:
    """Retrieve lexical candidates, then review each candidate for known conflicts."""
    candidates = []
    for a in left:
        for b in right:
            if _similarity(a, b) >= threshold:
                candidates.append((a, b))
    return review_pairs(candidates)


def write_outputs(left: list[Field], right: list[Field], matches: list[dict], outdir: str | Path) -> None:
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "fields.json").write_text(
        json.dumps({"left": [asdict(x) for x in left], "right": [asdict(x) for x in right]}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (out / "matches.json").write_text(json.dumps(matches, ensure_ascii=False, indent=2), encoding="utf-8")
    cols = list(matches[0].keys()) if matches else [
        "left_key", "left_label", "right_key", "right_label", "lexical_score", "conflicts", "suggestion", "automatic_merge"
    ]
    with (out / "matches.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=cols)
        writer.writeheader()
        for row in matches:
            item = dict(row)
            item["conflicts"] = "; ".join(item["conflicts"])
            writer.writerow(item)
    rows = []
    for match in matches:
        conflict = "<br>".join(match["conflicts"]) or "None detected"
        rows.append(
            f"<tr><td>{match['lexical_score']:.2f}</td>"
            f"<td>{_html(match['left_label'])}<small>{_html(match['left_locator'])}</small></td>"
            f"<td>{_html(match['right_label'])}<small>{_html(match['right_locator'])}</small></td>"
            f"<td>{conflict}</td><td>{match['suggestion']}</td></tr>"
        )
    html = f"""<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>FieldWeave crosswalk</title><style>body{{font:15px system-ui;max-width:1200px;margin:40px auto;padding:0 20px;color:#20242a}}table{{border-collapse:collapse;width:100%}}th,td{{padding:12px;border-bottom:1px solid #ddd;text-align:left;vertical-align:top}}small{{display:block;color:#666;margin-top:5px}}code{{background:#eee;padding:2px 5px}} .note{{background:#f3f5f7;padding:14px;border-radius:8px}}</style><h1>FieldWeave crosswalk</h1><p class='note'>Lexical candidate matches only. Similar wording does not establish equivalent definitions, populations, denominators, periods, or reporting rules. No records are automatically merged. Human review is required.</p><p>Left fields: {len(left)} · Right fields: {len(right)} · Candidate pairs: {len(matches)}</p><table><thead><tr><th>Lexical score</th><th>Source A field</th><th>Source B field</th><th>Detected conflicts</th><th>Review state</th></tr></thead><tbody>{''.join(rows)}</tbody></table></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")


def _html(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&#39;"))

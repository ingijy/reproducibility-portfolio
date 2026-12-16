# FieldWeave v0.6.0

Experimental local-first tooling for extracting fields from blank reporting forms and auditing exported crosswalks. It is not a validated semantic-equivalence engine or a compliance decision-maker.

## Install

Python 3.10+:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e .
```

## Compare two forms

```bash
fieldweave compare examples/funder_a.csv examples/funder_b.csv --out output
```

Open `output/report.html`. The tool extracts CSV, XLSX/XLSM, text-based PDF, and DOCX content, retains source locators, and produces lexical candidate pairs with heuristic contradiction flags. It never automatically merges fields.

## Audit a crosswalk

An explicit cardinality policy is mandatory:

```bash
fieldweave audit-crosswalk crosswalk.csv --policy global-one-to-one --out audit-output
```

Supported policies:
- `global-one-to-one`: a variable may occur in at most one pair overall.
- `per-instrument-pair`: a variable may occur once against each counterpart instrument; both instrument-ID columns are required.
- `many-to-many`: endpoint reuse is allowed.

The audit checks missing endpoints, self-pairs, duplicate unordered pairs, endpoint reuse, inconsistent instrument identity, and invalid similarity scores. It does not edit or repair the source CSV. Error-severity findings return a non-zero exit code.

## Audit numeric subset constraints

Use explicit, source-cited rules to check values in an exported reporting dataset:

```bash
fieldweave audit-values examples/cdc_observations_valid.csv --rules examples/cdc_subset_rules.json --out audit
```

The input CSV must include `metric_id`, `period`, `group_key`, `value`, and `unit`. Comparisons are made only for aligned period and group keys. Missing counterpart values are warnings, never assumed zeros. A rule can be inspected in `../docs/SUBSET_CONSTRAINTS.md`.

## Tests

```bash
pip install -e . pytest
pytest -q
```

## Limits and privacy

- Lexical scores are not probabilities and do not prove semantic equivalence.
- Heuristic contradictions are incomplete and can be wrong.
- Counting-basis checks can distinguish explicitly documented unique-person counts from repeated test/visit events; absent source definitions remain unknown.
- Use the Python API to audit an already-proposed mapping regardless of lexical similarity:

```python
from fieldweave.core import Field, review_pairs

left = Field("form_a.pdf", "page 2, PM-8", "Number of people served",
              context="Count UNIQUE people served in the reporting period.")
right = Field("form_b.pdf", "page 3, PM-12", "Number of people tested",
               context="Count the person each time they are tested.")
result = review_pairs([(left, right)])
print(result[0]["conflicts"])
```

`compare()` remains a lexical candidate-retrieval function; `review_pairs()` audits pairs proposed by a human or another matching system.
- EPA's label-first, multi-sheet P2 grant workbook has a dedicated read-only extractor that retains sheet/cell locators.
- Numerator/denominator, universe, disaggregation, target, and subset invariants are not yet fully modeled as typed fields.
- Scanned PDFs, nested skip logic, denominators, and complex response scales are not reliably understood.
- No real-user time savings or product-market fit has been established.
- Use blank templates only. Do not process personal or sensitive client records.
- No model API or external service is called by the local prototype.

See the parent project directory for competitive research, the Harmony R runtime investigation, and validation evidence.

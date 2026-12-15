"""Tests directed at mistakes that change the scientific interpretation."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import analyze


def row(project, mutation, index, status="Killed"):
    return {"filename": project, "mutation": str(mutation), "status": status, "foundidx": str(index)}


def small_case():
    return [row("A", "1 ", 19), row("A", 1, 0), row("A", 1, 0),
            row("B", 1, 20), row("A", 2, "None", "Survived"),
            row("A", 3, "None"), row("A", 4, 499), row("C", 1, "None", "Survived")]


class AggregationChecks(unittest.TestCase):
    def test_duplicate_records_namespace_and_row_order(self):
        a = analyze.summarize(small_case())
        self.assertEqual(a["denominator"], 3)
        self.assertEqual({p["input_limit"]: p["mutations_found"] for p in a["curve"] if p["input_limit"] in (1,20,100,500)},
                         {1: 1, 20: 1, 100: 2, 500: 3})
        self.assertEqual(a["curve"], analyze.summarize(list(reversed(small_case())))["curve"])
        self.assertTrue(a["cross_checks"]["threshold_sets_agree"])

    def test_zero_based_threshold_and_last_input_boundaries(self):
        a = analyze.summarize([row("P", 1, 0), row("P", 2, 19), row("P", 3, 20), row("P", 4, 499)])
        counts = {p["input_limit"]: p["mutations_found"] for p in a["curve"]}
        self.assertEqual([counts[n] for n in (0,1,20,30,500)], [0,1,2,3,4])

    def test_missing_values_are_reported_but_invalid_values_fail(self):
        a = analyze.aggregate_rows([row("P", 1, "None"), row("P", 2, ""), row("P", 3, "0.0")])
        self.assertEqual(a["row_counts"]["killed_rows_missing_index"], 2)
        self.assertEqual(a["earliest"], {("P", 3): 1})
        for value in ("invalid", "NaN", "Infinity", "-1", "500", "19.5"):
            with self.subTest(value=value), self.assertRaises(analyze.DataValidationError):
                analyze.aggregate_rows([row("P", 1, value)])

    def test_project_weighting_and_undefined_fraction(self):
        a = analyze.summarize(small_case())
        self.assertEqual(a["eligible_project_count"], 2)
        self.assertEqual(a["projects_with_undefined_conditional_fraction"], ["C"])
        self.assertEqual(a["pooled_fraction_20"]["numerator"], 1)
        self.assertEqual(a["pooled_fraction_20"]["denominator"], 3)
        self.assertEqual(a["equal_project_mean_fraction_20"]["percent"], 25.0)
        lo = {p["omitted_project"]: p["fraction_20"]["percent"] for p in a["leave_one_project_out"]}
        self.assertEqual(lo, {"A": 0.0, "B": 50.0})
        self.assertTrue(a["cross_checks"]["project_totals_and_weighted_mean_agree"])

    def test_schema_and_empty_conditional_denominator_fail(self):
        for text in ("filename,status,foundidx\nP,Killed,0\n",
                     "filename,mutation,status,foundidx,foundidx\nP,1,Killed,0,0\n",
                     "filename,mutation,status,foundidx\nP,1,Killed\n"):
            with self.subTest(text=text), self.assertRaises(analyze.DataValidationError):
                analyze.read_rows(text.encode())
        with self.assertRaises(analyze.DataValidationError):
            analyze.summarize([row("P", 1, "None", "Survived")])
        with self.assertRaises(analyze.DataValidationError):
            analyze.summarize([row("P", 1, 0, "Unknown")])


class FileContractChecks(unittest.TestCase):
    def test_changed_input_is_refused_before_output_creation(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            changed = folder / "changed.csv"
            changed.write_bytes(analyze.DEFAULT_INPUT.read_bytes() + b"\n")
            output = folder / "out"
            with self.assertRaises(analyze.DataValidationError):
                analyze.run_analysis(changed, output)
            self.assertFalse(output.exists())

    def test_existing_output_is_preserved(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "out"
            output.mkdir()
            sentinel = output / "results.json"
            sentinel.write_bytes(b"earlier recorded result\n")
            before = hashlib.sha256(sentinel.read_bytes()).hexdigest()
            with self.assertRaises(FileExistsError):
                analyze.run_analysis(analyze.DEFAULT_INPUT, output)
            self.assertEqual(hashlib.sha256(sentinel.read_bytes()).hexdigest(), before)

    def test_pinned_dataset_end_to_end_and_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "out"
            result = analyze.run_analysis(analyze.DEFAULT_INPUT, output)
            a = result["analysis"]
            self.assertEqual(a["denominator"], 337)
            self.assertEqual({p["input_limit"]: p["mutations_found"] for p in a["curve"] if p["input_limit"] in (1,20,100,350)},
                             {1: 185, 20: 257, 100: 291, 350: 322})
            self.assertTrue(a["four_paper_percentages_match"])
            self.assertFalse(result["provenance"]["operator_identity_verified"])
            manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
            self.assertTrue(manifest["complete"])
            for name, digest in manifest["files"].items():
                self.assertEqual(hashlib.sha256((output / name).read_bytes()).hexdigest(), digest)


if __name__ == "__main__":
    unittest.main()

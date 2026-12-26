"""Regression checks and deliberate counterexamples. No network access."""
from copy import deepcopy
from decimal import Decimal
from fractions import Fraction
import unittest

from verify import ROOT, html_check, read_case, verify


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.e, self.rows = read_case()

    def test_crossfoot_in_taels(self):
        # Second encoding from the right-to-left readings, in decimal taels.
        pieces = ("262.156", "300", "200", "500", "60", "100", "100", "100",
                  "100", "540.154", "1000", "300", "1000")
        observed = tuple(Decimal(r["amount"]) / 1000 for r in self.rows
                         if r["kind"] == "silver" and r["role"] == "entry")
        self.assertEqual(observed, tuple(map(Decimal, pieces)))
        self.assertEqual(sum(observed), Decimal("4562.310"))
        self.assertEqual(verify(self.e, self.rows)[1::2], (240000, 9445))

    def test_threshold_without_rounding(self):
        s, w, bound, _ = verify(self.e, self.rows)
        self.assertEqual(s + w / bound, 4800)
        self.assertEqual(s + Fraction(w, 1000), Fraction(480231, 100))
        for r in range(800, 1601):
            self.assertEqual(s + Fraction(w, r) > 4800, r <= 1009)

    def test_entries(self):
        for index, edit in [
            (0, {"amount": "262000", "reading": "二百六十二兩"}),
            (3, {"amount": "240"}), (3, {"unit": "li"}),
            (3, {"y_min": "760"}), (5, {"x_min": "2800"}),
            (14, {"amount": "4562000", "reading": "四千五百六十二兩"}),
            (15, {"role": "entry"}),
        ]:
            with self.subTest(index=index, edit=edit):
                rows = deepcopy(self.rows)
                rows[index].update(edit)
                with self.assertRaises(ValueError):
                    verify(self.e, rows)

    def test_missing_or_duplicate(self):
        for rows in (self.rows[:3] + self.rows[4:], self.rows + [self.rows[3]]):
            with self.subTest(n=len(rows)), self.assertRaises(ValueError):
                verify(self.e, rows)

    def test_unsupported_interpretations(self):
        for path, value in [
            (("works", "actual_wen_per_tael"), 1000),
            (("works", "metric_volume"), 9445),
            (("works", "record_year"), 1804),
            (("works", "reported_taels", "operator"), "="),
            (("readings", 1, "sibu"), "杜於橋"),
            (("readings", 2, "sibu_page"), 6),
            (("readings", 5, "wul"), "四千五百五十一方"),
            (("web", "views", 0, "bridge"), "杜於橋"),
        ]:
            with self.subTest(path=path):
                e = deepcopy(self.e)
                obj = e
                for key in path[:-1]:
                    obj = obj[key]
                obj[path[-1]] = value
                with self.assertRaises(ValueError):
                    verify(e, self.rows)

    def test_offline_copy(self):
        html_check(ROOT / "hangzhou-1804.html", self.e, self.rows)
        self.rows[0]["x_min"] = "0"
        with self.assertRaises(ValueError):
            html_check(ROOT / "hangzhou-1804.html", self.e, self.rows)


if __name__ == "__main__":
    unittest.main()

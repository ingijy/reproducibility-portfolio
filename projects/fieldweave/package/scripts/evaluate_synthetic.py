"""Evaluate the small authored synthetic candidate-retrieval diagnostic."""
from __future__ import annotations
import csv
import re
from pathlib import Path
from fieldweave.core import Field, compare, _tokens

ROOT = Path(__file__).resolve().parents[1]


def legacy_score(a: Field, b: Field) -> float:
    ta, tb = _tokens(a.label + " " + a.context), _tokens(b.label + " " + b.context)
    if not ta or not tb:
        return 0.0
    jaccard = len(ta & tb) / len(ta | tb)
    containment = len(ta & tb) / min(len(ta), len(tb))
    score = 0.65 * jaccard + 0.35 * containment
    if re.sub(r"\s+", " ", a.label.lower()).strip() == re.sub(r"\s+", " ", b.label.lower()).strip():
        score = max(score, 1.0)
    return round(score, 4)


def metrics(rows):
    tp = sum(expected and predicted for expected, predicted, _ in rows)
    fp = sum((not expected) and predicted for expected, predicted, _ in rows)
    fn = sum(expected and (not predicted) for expected, predicted, _ in rows)
    tn = sum((not expected) and (not predicted) for expected, predicted, _ in rows)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return tp, fp, fn, tn, precision, recall


def main():
    cases = list(csv.DictReader((ROOT / "benchmarks/semantic_pairs.csv").open(encoding="utf-8")))
    old_rows, new_rows = [], []
    for row in cases:
        left = Field("left", "row 1", row["left"])
        right = Field("right", "row 1", row["right"])
        expected = row["expected_overlap"] == "1"
        old_pred = legacy_score(left, right) >= 0.30
        matches = compare([left], [right], threshold=0.30)
        new_pred = bool(matches)
        flagged = bool(matches and matches[0]["conflicts"])
        old_rows.append((expected, old_pred, False))
        new_rows.append((expected, new_pred, flagged))
    for name, rows in (("legacy lexical", old_rows), ("v0.2 candidate retrieval", new_rows)):
        tp, fp, fn, tn, precision, recall = metrics(rows)
        print(f"{name}: TP={tp} FP={fp} FN={fn} TN={tn} precision={precision:.3f} recall={recall:.3f}")
    negatives = [(expected, predicted, flagged) for expected, predicted, flagged in new_rows if not expected and predicted]
    print(f"negative candidate pairs with explicit conflict: {sum(flagged for _, _, flagged in negatives)}/{len(negatives)}")


if __name__ == "__main__":
    main()

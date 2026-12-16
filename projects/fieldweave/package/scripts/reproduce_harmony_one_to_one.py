"""Reproduce the one-to-one endpoint reuse in Harmony's greedy crosswalk loop.

Source inspected: harmonydata/harmony, generate_crosswalk_table.py at
74981421abcdfe6c3eefeaac701b33c6565a0321 (2026-12-16).
This script isolates and replays the relevant selection bookkeeping; it does
not import or execute the full Harmony package.
"""
from __future__ import annotations
import numpy as np


def current_harmony_bookkeeping(similarity: np.ndarray):
    coord_to_sim = {}
    for q2 in range(similarity.shape[0]):
        for q1 in range(similarity.shape[1]):
            if q2 > q1:
                coord_to_sim[(q2, q1)] = abs(similarity[q2, q1])
    used_x, used_y = set(), set()
    selected = []
    for (q2, q1), score in sorted(coord_to_sim.items(), key=lambda item: item[1], reverse=True):
        if q1 not in used_x and q2 not in used_y:
            selected.append((q1, q2, float(score)))
            used_x.add(q1)
            used_y.add(q2)
    return selected


def corrected_global_bookkeeping(similarity: np.ndarray):
    coord_to_sim = {}
    for q2 in range(similarity.shape[0]):
        for q1 in range(similarity.shape[1]):
            if q2 > q1:
                coord_to_sim[(q2, q1)] = abs(similarity[q2, q1])
    used, selected = set(), []
    for (q2, q1), score in sorted(coord_to_sim.items(), key=lambda item: item[1], reverse=True):
        if q1 not in used and q2 not in used:
            selected.append((q1, q2, float(score)))
            used.update((q1, q2))
    return selected


def main():
    similarity = np.array([[1.00, 0.95, 0.80], [0.95, 1.00, 0.90], [0.80, 0.90, 1.00]])
    current = current_harmony_bookkeeping(similarity)
    corrected = corrected_global_bookkeeping(similarity)
    current_nodes = [node for left, right, _ in current for node in (left, right)]
    corrected_nodes = [node for left, right, _ in corrected for node in (left, right)]
    assert len(current_nodes) != len(set(current_nodes))
    assert len(corrected_nodes) == len(set(corrected_nodes))
    print("Current selection:", current, "unique endpoints:", len(current_nodes) == len(set(current_nodes)))
    print("Global-set control:", corrected, "unique endpoints:", len(corrected_nodes) == len(set(corrected_nodes)))


if __name__ == "__main__":
    main()

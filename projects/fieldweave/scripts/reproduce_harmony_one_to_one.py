"""Reproduce the one-to-one endpoint reuse in Harmony's greedy crosswalk loop.

Source inspected: harmonydata/harmony commit
7a621e1cfec0e7e08044a2301466ae22388da7f5.
This isolates the selection bookkeeping; it does not execute Harmony itself.
"""
from __future__ import annotations
import numpy as np


def current_harmony_bookkeeping(similarity: np.ndarray) -> list[tuple[int, int, float]]:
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


def corrected_global_bookkeeping(similarity: np.ndarray) -> list[tuple[int, int, float]]:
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
    similarity = np.array([
        [1.00, 0.95, 0.80],
        [0.95, 1.00, 0.90],
        [0.80, 0.90, 1.00],
    ])
    current = current_harmony_bookkeeping(similarity)
    corrected = corrected_global_bookkeeping(similarity)
    current_nodes = [node for left, right, _ in current for node in (left, right)]
    corrected_nodes = [node for left, right, _ in corrected for node in (left, right)]
    current_unique = len(current_nodes) == len(set(current_nodes))
    corrected_unique = len(corrected_nodes) == len(set(corrected_nodes))
    print("Current Harmony bookkeeping:", current)
    print("Current endpoint uniqueness:", current_unique)
    print("Single-used-set control:", corrected)
    print("Corrected endpoint uniqueness:", corrected_unique)
    assert not current_unique
    assert corrected_unique

    # Equal-score tie: Python's stable sort preserves q2/q1 insertion order.
    tied = np.array([
        [1.00, 0.50, 0.50],
        [0.50, 1.00, 0.50],
        [0.50, 0.50, 1.00],
    ])
    tied_current = current_harmony_bookkeeping(tied)
    tied_nodes = [node for left, right, _ in tied_current for node in (left, right)]
    print("Equal-score current selection:", tied_current)
    print("Equal-score endpoint uniqueness:", len(tied_nodes) == len(set(tied_nodes)))
    assert len(tied_nodes) != len(set(tied_nodes))


if __name__ == "__main__":
    main()

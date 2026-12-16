"""Finite enumeration of the inspected Harmony endpoint-bookkeeping rule."""
from __future__ import annotations
from itertools import combinations, permutations
import json
from pathlib import Path
import numpy as np


def select(similarity: np.ndarray, global_set: bool):
    edges = []
    for q2 in range(similarity.shape[0]):
        for q1 in range(similarity.shape[1]):
            if q2 > q1:
                edges.append((q2, q1, abs(float(similarity[q2, q1]))))
    edges.sort(key=lambda item: item[2], reverse=True)
    used_x, used_y, used = set(), set(), set()
    selected = []
    for q2, q1, score in edges:
        available = (q1 not in used and q2 not in used) if global_set else (q1 not in used_x and q2 not in used_y)
        if not available:
            continue
        selected.append((q1, q2, score))
        if global_set:
            used.update((q1, q2))
        else:
            used_x.add(q1)
            used_y.add(q2)
    return selected


def unique_endpoints(edges):
    nodes = [node for left, right, _ in edges for node in (left, right)]
    return len(nodes) == len(set(nodes))


def run(n: int) -> dict:
    pairs = list(combinations(range(n), 2))
    total = violations = fixed_violations = 0
    for ranking in permutations(range(1, len(pairs) + 1)):
        matrix = np.eye(n, dtype=float)
        for (left, right), rank in zip(pairs, ranking):
            matrix[left, right] = matrix[right, left] = rank / (len(pairs) + 1)
        old = select(matrix, False)
        fixed = select(matrix, True)
        total += 1
        violations += not unique_endpoints(old)
        fixed_violations += not unique_endpoints(fixed)
    return {"nodes": n, "distinct_edge_weight_orderings": total,
            "current_logic_endpoint_reuse_cases": violations,
            "current_logic_violation_rate": violations / total,
            "global_set_endpoint_reuse_cases": fixed_violations}


def main():
    results = [run(3), run(4)]
    output = Path("benchmarks/harmony_one_to_one_exhaustive.json")
    output.write_text(json.dumps({"scope": "isolated finite check, not full Harmony execution",
                                  "results": results}, indent=2), encoding="utf-8")
    assert [x["current_logic_endpoint_reuse_cases"] for x in results] == [4, 440]
    assert all(x["global_set_endpoint_reuse_cases"] == 0 for x in results)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()

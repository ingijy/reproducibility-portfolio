"""Source-level truth-table reproduction for Harmony R 0.3.3 threshold logic.

This is NOT an R runtime execution. It mirrors the inspected conditional and
compares it with the documented absolute-threshold contract and Python port.
"""
from __future__ import annotations


def r_port_includes(score: float, threshold: float) -> bool:
    # Mirrors R/generate_crosswalk_table.R:
    # if (j > i && similarity[[i]][[j]] > threshold)
    return score > threshold


def documented_contract_includes(score: float, threshold: float) -> bool:
    # The R roxygen/Rd docs say the threshold is applied to the absolute match value.
    # The Python implementation also uses abs(score) >= threshold.
    return abs(score) >= threshold


def main() -> None:
    cases = [
        (-0.80, 0.60),
        (-0.60, 0.60),
        (0.60, 0.60),
        (0.80, 0.60),
    ]
    print("score,threshold,R_source_logic,documented_and_python_contract")
    for score, threshold in cases:
        r_value = r_port_includes(score, threshold)
        expected = documented_contract_includes(score, threshold)
        print(f"{score},{threshold},{r_value},{expected}")
    assert r_port_includes(-0.80, 0.60) is False
    assert documented_contract_includes(-0.80, 0.60) is True
    assert r_port_includes(0.60, 0.60) is False
    assert documented_contract_includes(0.60, 0.60) is True
    assert r_port_includes(0.80, 0.60) is True
    assert documented_contract_includes(0.80, 0.60) is True


if __name__ == "__main__":
    main()

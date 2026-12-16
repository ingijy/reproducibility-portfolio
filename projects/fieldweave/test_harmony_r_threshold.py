from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

SCRIPT = Path(__file__).parent / "scripts" / "reproduce_harmony_r_threshold.py"
spec = spec_from_file_location("reproduce_harmony_r_threshold", SCRIPT)
module = module_from_spec(spec)
spec.loader.exec_module(module)


def test_negative_similarity_is_dropped_by_inspected_r_conditional():
    assert module.r_port_includes(-0.80, 0.60) is False
    assert module.documented_contract_includes(-0.80, 0.60) is True


def test_exact_threshold_boundary_differs_between_r_and_python_contract():
    assert module.r_port_includes(0.60, 0.60) is False
    assert module.documented_contract_includes(0.60, 0.60) is True


def test_positive_above_threshold_is_consistent():
    assert module.r_port_includes(0.80, 0.60) is True
    assert module.documented_contract_includes(0.80, 0.60) is True

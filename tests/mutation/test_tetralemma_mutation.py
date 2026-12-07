"""Mutation-sensitivity tests for tetralemma-sunkcost-gate."""
from __future__ import annotations

from tetralemma_sunkcost_gate import lint_sunkcost_purchase, solve_catuskoti_tetralemma


def test_mutation_cooling_off_and_abort() -> None:
    clean = lint_sunkcost_purchase(0.0, 100.0, 300.0, cooling_off_threshold=500.0)
    assert clean["proceed"] is True
    assert clean["verdict"] == "proceed_forward_ev"

    cool = lint_sunkcost_purchase(0.0, 600.0, 900.0, cooling_off_threshold=500.0)
    assert cool["cooling_off_required"] is True
    assert cool["proceed"] is False
    assert cool["verdict"] == "cool_off_review"

    abort = lint_sunkcost_purchase(5000.0, 600.0, 400.0, cooling_off_threshold=500.0)
    assert abort["sunk_cost_fallacy_risk"] is True
    assert abort["verdict"] == "abort_sunk_cost"


def test_mutation_tetralemma_winner_shifts() -> None:
    c_a = [{"id": "1", "weight": 1.0, "satisfies_a": True, "satisfies_b": False}]
    assert solve_catuskoti_tetralemma("A", "B", c_a)["recommended_corner"] == "A"

    c_b = [{"id": "1", "weight": 1.0, "satisfies_a": False, "satisfies_b": True}]
    assert solve_catuskoti_tetralemma("A", "B", c_b)["recommended_corner"] == "B"

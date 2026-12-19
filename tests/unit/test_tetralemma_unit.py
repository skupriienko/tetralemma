"""Unit tests for tetralemma."""

from __future__ import annotations

from tetralemma import (
    BayesianEvidence,
    TetralemmaConstraint,
    audit_decision_gate,
    lint_sunkcost_purchase,
    ping_raw,
    run_doctor,
    score_brier_calibration,
    solve_catuskoti_tetralemma,
    update_bayesian_belief,
    using_rust_backend,
)


def test_rust_backend_and_tetralemma_parity() -> None:
    assert using_rust_backend()
    ping_res = ping_raw(backend="rust")
    assert ping_res["pong"] is True
    assert ping_res["forbid_unsafe"] is True

    constraints = [
        TetralemmaConstraint(
            id="c1",
            weight=1.0,
            satisfies_a=False,
            satisfies_b=False,
            separable=True,
            invertible=True,
        ).to_dict()
    ]
    r_tet = solve_catuskoti_tetralemma("Monolith", "Microservices", constraints, backend="rust")
    p_tet = solve_catuskoti_tetralemma("Monolith", "Microservices", constraints, backend="python")
    assert r_tet == p_tet
    assert r_tet["recommended_corner"] == "Neither"


def test_bayes_sunkcost_and_audit_parity() -> None:
    liks = [BayesianEvidence(evidence="benchmark", p_e_given_h=0.8, p_e_given_not_h=0.2).to_dict()]
    r_bel = update_bayesian_belief(0.5, liks, outcome=1, backend="rust")
    p_bel = update_bayesian_belief(0.5, liks, outcome=1, backend="python")
    assert r_bel == p_bel
    assert r_bel["posterior"] == 0.8
    assert r_bel["brier_score"] == 0.04

    r_sunk = lint_sunkcost_purchase(10000.0, 600.0, 400.0, backend="rust")
    p_sunk = lint_sunkcost_purchase(10000.0, 600.0, 400.0, backend="python")
    assert r_sunk == p_sunk
    assert r_sunk["sunk_cost_fallacy_risk"] is True
    assert r_sunk["verdict"] == "abort_sunk_cost"

    assert score_brier_calibration([(0.9, 1.0), (0.1, 0.0)])["grade"] == "excellent"
    assert run_doctor()["parity_ok"] is True

    bundle = {
        "option_a": "A",
        "option_b": "B",
        "constraints": [{"id": "c1", "weight": 1.0, "satisfies_a": True}],
        "prior": 0.5,
        "likelihoods": liks,
        "sunk_spend": 0.0,
        "future_cost": 100.0,
        "expected_future_value": 400.0,
    }
    assert audit_decision_gate(bundle, backend="rust") == audit_decision_gate(
        bundle, backend="python"
    )

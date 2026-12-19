"""Quickstart example demonstrating tetralemma solver, Bayesian belief update, and sunk-cost gate."""

from __future__ import annotations

from tetralemma import (
    BayesianEvidence,
    TetralemmaConstraint,
    audit_decision_gate,
    lint_sunkcost_purchase,
    run_doctor,
    score_brier_calibration,
    solve_catuskoti_tetralemma,
    update_bayesian_belief,
)


def main() -> None:
    doc = run_doctor()
    assert doc["ok"] is True, f"Doctor failed: {doc}"

    constraints = [
        TetralemmaConstraint(
            id="latency",
            weight=2.0,
            satisfies_a=False,
            satisfies_b=False,
            separable=True,
            invertible=True,
        ).to_dict(),
        TetralemmaConstraint(
            id="ops_budget",
            weight=1.0,
            satisfies_a=True,
            satisfies_b=False,
            separable=True,
            invertible=False,
        ).to_dict(),
    ]
    tet = solve_catuskoti_tetralemma(
        "Keep Monolith",
        "Rewrite Microservices",
        constraints,
        problem="Scaling bottleneck vs team capacity",
    )
    assert tet["ok"] is True
    assert tet["recommended_corner"] in {"A", "B", "Both", "Neither"}

    evidence = [
        BayesianEvidence(
            evidence="canary_latency_improved",
            p_e_given_h=0.85,
            p_e_given_not_h=0.20,
        ).to_dict()
    ]
    bel = update_bayesian_belief(0.4, evidence, outcome=1.0)
    assert bel["ok"] is True
    assert bel["posterior"] > 0.4

    sunk = lint_sunkcost_purchase(
        sunk_spend=50_000.0,
        future_cost=12_000.0,
        expected_future_value=8_000.0,
    )
    assert sunk["verdict"] == "abort_sunk_cost"
    assert sunk["proceed"] is False

    cal = score_brier_calibration([(0.8, 1.0), (0.2, 0.0)])
    assert cal["ok"] is True
    assert cal["grade"] == "excellent"

    gate = audit_decision_gate(
        {
            "problem": "Continue legacy migration?",
            "option_a": "Continue",
            "option_b": "Freeze",
            "constraints": constraints,
            "prior": 0.5,
            "likelihoods": evidence,
            "sunk_spend": 10_000.0,
            "future_cost": 200.0,
            "expected_future_value": 900.0,
        }
    )
    assert gate["ok"] is True
    print("Quickstart passed:", tet["recommended_corner"], bel["posterior"], sunk["verdict"])


if __name__ == "__main__":
    main()

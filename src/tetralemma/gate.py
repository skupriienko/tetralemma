"""High-level Catuskoti tetralemma, Bayesian belief, and sunk-cost gate API."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from .rust_core import (
    lint_sunkcost_purchase_raw,
    ping_raw,
    solve_catuskoti_tetralemma_raw,
    update_bayesian_belief_raw,
    using_rust_backend,
)


def solve_catuskoti_tetralemma(
    option_a: str,
    option_b: str,
    constraints: Sequence[Mapping[str, Any]],
    *,
    problem: str = "",
    backend: str = "auto",
) -> dict[str, Any]:
    """Expand binary A vs B deadlocks across Nagarjuna's 4 Catuskoti corners."""
    return solve_catuskoti_tetralemma_raw(
        option_a, option_b, constraints, problem=problem, backend=backend
    )


def update_bayesian_belief(
    prior: float,
    likelihoods: Sequence[Mapping[str, Any]],
    *,
    outcome: float | bool | None = None,
    backend: str = "auto",
) -> dict[str, Any]:
    """Perform sequential log-odds Bayesian belief update with optional Brier score."""
    return update_bayesian_belief_raw(prior, likelihoods, outcome=outcome, backend=backend)


def lint_sunkcost_purchase(
    sunk_spend: float,
    future_cost: float,
    expected_future_value: float,
    *,
    opportunity_cost: float = 0.0,
    cooling_off_threshold: float = 500.0,
    backend: str = "auto",
) -> dict[str, Any]:
    """Evaluate forward expected value while ignoring historical sunk spend."""
    return lint_sunkcost_purchase_raw(
        sunk_spend,
        future_cost,
        expected_future_value,
        opportunity_cost=opportunity_cost,
        cooling_off_threshold=cooling_off_threshold,
        backend=backend,
    )


def score_brier_calibration(predictions: Sequence[tuple[float, float]]) -> dict[str, Any]:
    """Compute mean Brier score over (probability, outcome) pairs."""
    if not predictions:
        return {"ok": True, "count": 0, "mean_brier": 0.0, "grade": "unrated"}
    total = sum(
        (max(0.0, min(1.0, float(p))) - max(0.0, min(1.0, float(y)))) ** 2 for p, y in predictions
    )
    mean_b = round(total / len(predictions), 4)
    grade = "excellent" if mean_b < 0.1 else ("good" if mean_b < 0.2 else "needs_calibration")
    return {"ok": mean_b < 0.25, "count": len(predictions), "mean_brier": mean_b, "grade": grade}


def audit_decision_gate(
    bundle: Mapping[str, Any],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Run tetralemma solver, Bayesian update, and sunk-cost linter on a combined bundle."""
    tet = solve_catuskoti_tetralemma(
        str(bundle.get("option_a", "A")),
        str(bundle.get("option_b", "B")),
        bundle.get("constraints") or [],
        problem=str(bundle.get("problem", "")),
        backend=backend,
    )
    bel = update_bayesian_belief(
        float(bundle.get("prior", 0.5)),
        bundle.get("likelihoods") or [],
        outcome=bundle.get("outcome"),
        backend=backend,
    )
    sunk = lint_sunkcost_purchase(
        float(bundle.get("sunk_spend", 0.0)),
        float(bundle.get("future_cost", 0.0)),
        float(bundle.get("expected_future_value", 0.0)),
        opportunity_cost=float(bundle.get("opportunity_cost", 0.0)),
        cooling_off_threshold=float(bundle.get("cooling_off_threshold", 500.0)),
        backend=backend,
    )
    return {
        "ok": bool(tet["ok"] and bel["ok"] and sunk["ok"]),
        "tetralemma": tet,
        "belief": bel,
        "sunk_cost": sunk,
    }


def run_doctor() -> dict[str, Any]:
    """Verify Rust worker availability and Rust/Python parity."""
    rust_avail = using_rust_backend()
    constraints = [{"id": "c1", "weight": 1.0, "satisfies_a": True, "satisfies_b": False}]
    py_res = solve_catuskoti_tetralemma("A", "B", constraints, backend="python")
    parity_ok = True
    ping_info = ping_raw(backend="auto")
    if rust_avail:
        rs_res = solve_catuskoti_tetralemma("A", "B", constraints, backend="rust")
        parity_ok = py_res == rs_res
    return {
        "ok": parity_ok,
        "rust_available": rust_avail,
        "forbid_unsafe": bool(ping_info.get("forbid_unsafe", True)),
        "parity_ok": parity_ok,
        "version": str(ping_info.get("version", "1.0.2")),
    }

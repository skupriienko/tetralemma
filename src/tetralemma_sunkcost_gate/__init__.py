"""tetralemma-sunkcost-gate: Catuskoti tetralemma solver, Bayesian belief updater, and sunk-cost linter."""
from __future__ import annotations

from .gate import (
    audit_decision_gate,
    lint_sunkcost_purchase,
    run_doctor,
    score_brier_calibration,
    solve_catuskoti_tetralemma,
    update_bayesian_belief,
)
from .models import BayesianEvidence, TetralemmaConstraint
from .rust_core import benchmark_backends, ping_raw, using_rust_backend

__version__ = "1.0.0"

__all__ = [
    "BayesianEvidence",
    "TetralemmaConstraint",
    "__version__",
    "audit_decision_gate",
    "benchmark_backends",
    "lint_sunkcost_purchase",
    "ping_raw",
    "run_doctor",
    "score_brier_calibration",
    "solve_catuskoti_tetralemma",
    "update_bayesian_belief",
    "using_rust_backend",
]

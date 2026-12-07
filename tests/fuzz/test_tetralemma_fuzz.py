"""Fuzz-style adversarial input tests for tetralemma-sunkcost-gate."""
from __future__ import annotations

import io
import json
import random

from tetralemma_sunkcost_gate import (
    lint_sunkcost_purchase,
    solve_catuskoti_tetralemma,
    update_bayesian_belief,
)
from tetralemma_sunkcost_gate.mcp_server import MAX_STDIN_LINE_BYTES, run_stdio_server


def test_fuzz_random_tetralemma_bayes_sunkcost() -> None:
    rng = random.Random(20260801)
    for _ in range(30):
        constraints = [
            {
                "id": f"c{i}",
                "weight": rng.uniform(0.0, 5.0),
                "satisfies_a": rng.choice([True, False]),
                "satisfies_b": rng.choice([True, False]),
                "separable": rng.choice([True, False]),
                "invertible": rng.choice([True, False]),
            }
            for i in range(rng.randint(0, 5))
        ]
        assert solve_catuskoti_tetralemma("X", "Y", constraints, backend="rust") == solve_catuskoti_tetralemma(
            "X", "Y", constraints, backend="python"
        )

        liks = [
            {
                "evidence": f"e{i}",
                "p_e_given_h": rng.uniform(0.01, 0.99),
                "p_e_given_not_h": rng.uniform(0.01, 0.99),
            }
            for i in range(rng.randint(0, 4))
        ]
        prior = rng.uniform(0.01, 0.99)
        assert update_bayesian_belief(prior, liks, outcome=1, backend="rust") == update_bayesian_belief(
            prior, liks, outcome=1, backend="python"
        )
        sunk = rng.uniform(0.0, 5000.0)
        fcost = rng.uniform(0.0, 1000.0)
        fval = rng.uniform(0.0, 1000.0)
        assert lint_sunkcost_purchase(sunk, fcost, fval, backend="rust") == lint_sunkcost_purchase(
            sunk, fcost, fval, backend="python"
        )


def test_fuzz_mcp_oversize_guard() -> None:
    oversized = "x" * (MAX_STDIN_LINE_BYTES + 16) + "\n"
    out = io.StringIO()
    run_stdio_server(io.StringIO(oversized), out)
    resp = json.loads(out.getvalue().strip())
    assert resp["error"]["code"] == -32600

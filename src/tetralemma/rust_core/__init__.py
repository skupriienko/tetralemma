"""Rust-first dispatch layer with exact pure-Python fallback parity."""

from __future__ import annotations

import time
from collections.abc import Mapping, Sequence
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'tetralemma-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}; expected 'auto', 'rust', or 'python'.")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def solve_catuskoti_tetralemma_raw(
    option_a: str,
    option_b: str,
    constraints: Sequence[Mapping[str, Any]],
    *,
    problem: str = "",
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(c) for c in constraints]
    res = _dispatch(
        "solve_catuskoti_tetralemma",
        {
            "option_a": option_a,
            "option_b": option_b,
            "constraints": norm,
            "problem": problem,
        },
        backend,
    )
    return (
        res
        if res is not None
        else fallback.solve_catuskoti_tetralemma(option_a, option_b, norm, problem=problem)
    )


def update_bayesian_belief_raw(
    prior: float,
    likelihoods: Sequence[Mapping[str, Any]],
    *,
    outcome: float | bool | None = None,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(lk) for lk in likelihoods]
    payload: dict[str, Any] = {"prior": prior, "likelihoods": norm}
    if outcome is not None:
        payload["outcome"] = outcome
    res = _dispatch("update_bayesian_belief", payload, backend)
    return res if res is not None else fallback.update_bayesian_belief(prior, norm, outcome=outcome)


def lint_sunkcost_purchase_raw(
    sunk_spend: float,
    future_cost: float,
    expected_future_value: float,
    *,
    opportunity_cost: float = 0.0,
    cooling_off_threshold: float = 500.0,
    backend: str = "auto",
) -> dict[str, Any]:
    res = _dispatch(
        "lint_sunkcost_purchase",
        {
            "sunk_spend": sunk_spend,
            "future_cost": future_cost,
            "expected_future_value": expected_future_value,
            "opportunity_cost": opportunity_cost,
            "cooling_off_threshold": cooling_off_threshold,
        },
        backend,
    )
    return (
        res
        if res is not None
        else fallback.lint_sunkcost_purchase(
            sunk_spend,
            future_cost,
            expected_future_value,
            opportunity_cost=opportunity_cost,
            cooling_off_threshold=cooling_off_threshold,
        )
    )


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    constraints = [
        {
            "id": "c1",
            "weight": 1.0,
            "satisfies_a": False,
            "satisfies_b": False,
            "separable": True,
            "invertible": True,
        }
    ]
    likelihoods = [{"evidence": "test", "p_e_given_h": 0.8, "p_e_given_not_h": 0.2}]

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.solve_catuskoti_tetralemma("A", "B", constraints)
        fallback.update_bayesian_belief(0.5, likelihoods, outcome=1)
        fallback.lint_sunkcost_purchase(1000.0, 200.0, 500.0)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            solve_catuskoti_tetralemma_raw("A", "B", constraints, backend="rust")
            update_bayesian_belief_raw(0.5, likelihoods, outcome=1, backend="rust")
            lint_sunkcost_purchase_raw(1000.0, 200.0, 500.0, backend="rust")
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    speedup = round(py_us / rust_us, 2) if (rust_us is not None and rust_us > 0) else None
    return {
        "ok": True,
        "iterations": iters,
        "rust_available": rust_avail,
        "rust_forbid_unsafe": True,
        "backend_active": "rust" if rust_avail else "python",
        "python_us_per_call": round(py_us, 2),
        "rust_us_per_call": round(rust_us, 2) if rust_us is not None else None,
        "speedup": speedup,
    }

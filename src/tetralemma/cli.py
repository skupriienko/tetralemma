"""Command-line interface for tetralemma (9 subcommands)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .gate import (
    audit_decision_gate,
    lint_sunkcost_purchase,
    run_doctor,
    score_brier_calibration,
    solve_catuskoti_tetralemma,
    update_bayesian_belief,
)
from .rust_core import benchmark_backends, ping_raw


def _read_json_input(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _emit(data: Any) -> None:
    print(json.dumps(data, indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="tetralemma",
        description="Catuskoti tetralemma solver, Bayesian log-odds/Brier updater, and sunk-cost purchase linter.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_tet = sub.add_parser(
        "solve-tetralemma", help="Solve Option A vs B deadlock across 4 Catuskoti corners"
    )
    p_tet.add_argument("input_json", type=Path)
    p_tet.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    p_bel = sub.add_parser("update-belief", help="Update Bayesian belief from likelihoods JSON")
    p_bel.add_argument("input_json", type=Path)
    p_bel.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    p_sunk = sub.add_parser(
        "lint-sunkcost", help="Evaluate forward EV ignoring historical sunk spend"
    )
    p_sunk.add_argument("--sunk-spend", type=float, default=0.0)
    p_sunk.add_argument("--future-cost", type=float, required=True)
    p_sunk.add_argument("--expected-value", type=float, required=True)
    p_sunk.add_argument("--opportunity-cost", type=float, default=0.0)
    p_sunk.add_argument("--cooling-off", type=float, default=500.0)
    p_sunk.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    p_aud = sub.add_parser("audit-gate", help="Run full tetralemma, belief, and sunk-cost audit")
    p_aud.add_argument("input_json", type=Path)
    p_aud.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    p_brier = sub.add_parser(
        "brier-check", help="Compute mean Brier calibration score from JSON pairs"
    )
    p_brier.add_argument("input_json", type=Path)

    sub.add_parser("doctor", help="Check Rust worker availability and Rust/Python parity")

    p_ping = sub.add_parser("ping", help="Ping the active backend")
    p_ping.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)

    if args.command == "solve-tetralemma":
        payload = _read_json_input(args.input_json)
        _emit(
            solve_catuskoti_tetralemma(
                str(payload.get("option_a", "A")),
                str(payload.get("option_b", "B")),
                payload.get("constraints", []),
                problem=str(payload.get("problem", "")),
                backend=args.backend,
            )
        )
        return 0
    if args.command == "update-belief":
        payload = _read_json_input(args.input_json)
        _emit(
            update_bayesian_belief(
                float(payload.get("prior", 0.5)),
                payload.get("likelihoods", []),
                outcome=payload.get("outcome"),
                backend=args.backend,
            )
        )
        return 0
    if args.command == "lint-sunkcost":
        _emit(
            lint_sunkcost_purchase(
                args.sunk_spend,
                args.future_cost,
                args.expected_value,
                opportunity_cost=args.opportunity_cost,
                cooling_off_threshold=args.cooling_off,
                backend=args.backend,
            )
        )
        return 0
    if args.command == "audit-gate":
        payload = _read_json_input(args.input_json)
        _emit(audit_decision_gate(payload, backend=args.backend))
        return 0
    if args.command == "brier-check":
        payload = _read_json_input(args.input_json)
        pairs = [
            (float(p[0]), float(p[1]))
            for p in (payload.get("predictions", []) if isinstance(payload, dict) else payload)
        ]
        _emit(score_brier_calibration(pairs))
        return 0
    if args.command == "doctor":
        _emit(run_doctor())
        return 0
    if args.command == "ping":
        _emit(ping_raw(backend=args.backend))
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations))
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

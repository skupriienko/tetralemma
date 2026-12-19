"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for tetralemma."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .gate import (
    audit_decision_gate,
    lint_sunkcost_purchase,
    run_doctor,
    score_brier_calibration,
    solve_catuskoti_tetralemma,
    update_bayesian_belief,
)
from .rust_core import benchmark_backends, ping_raw

SERVER_NAME = "tetralemma-mcp"
SERVER_VERSION = "1.0.2"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "tetralemma_solve",
        "description": "Expand binary Option A vs B deadlocks across Nagarjuna's 4 Catuskoti corners.",
        "inputSchema": {
            "type": "object",
            "required": ["option_a", "option_b", "constraints"],
            "properties": {
                "option_a": {"type": "string"},
                "option_b": {"type": "string"},
                "constraints": {"type": "array"},
                "problem": {"type": "string"},
                "backend": {"type": "string"},
            },
        },
    },
    {
        "name": "tetralemma_update_belief",
        "description": "Sequential log-odds Bayesian belief updater with optional Brier score.",
        "inputSchema": {
            "type": "object",
            "required": ["prior", "likelihoods"],
            "properties": {
                "prior": {"type": "number"},
                "likelihoods": {"type": "array"},
                "outcome": {"type": "number"},
                "backend": {"type": "string"},
            },
        },
    },
    {
        "name": "tetralemma_lint_sunkcost",
        "description": "Evaluate forward expected value ignoring historical sunk spend.",
        "inputSchema": {
            "type": "object",
            "required": ["future_cost", "expected_future_value"],
            "properties": {
                "sunk_spend": {"type": "number"},
                "future_cost": {"type": "number"},
                "expected_future_value": {"type": "number"},
                "opportunity_cost": {"type": "number"},
                "cooling_off_threshold": {"type": "number"},
                "backend": {"type": "string"},
            },
        },
    },
    {
        "name": "tetralemma_audit_gate",
        "description": "Run full Catuskoti tetralemma, Bayesian belief, and sunk-cost gate audit.",
        "inputSchema": {
            "type": "object",
            "required": ["bundle"],
            "properties": {"bundle": {"type": "object"}, "backend": {"type": "string"}},
        },
    },
    {
        "name": "tetralemma_brier_check",
        "description": "Compute mean Brier calibration score over (probability, outcome) pairs.",
        "inputSchema": {
            "type": "object",
            "required": ["predictions"],
            "properties": {"predictions": {"type": "array"}},
        },
    },
    {
        "name": "tetralemma_doctor",
        "description": "Verify Pure Safe Rust worker availability and Rust/Python parity.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "tetralemma_ping",
        "description": "Ping the active Rust or Python backend.",
        "inputSchema": {"type": "object", "properties": {"backend": {"type": "string"}}},
    },
    {
        "name": "tetralemma_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    backend = str(args.get("backend", "auto"))
    if name == "tetralemma_solve":
        return solve_catuskoti_tetralemma(
            str(args["option_a"]),
            str(args["option_b"]),
            args["constraints"],
            problem=str(args.get("problem", "")),
            backend=backend,
        )
    if name == "tetralemma_update_belief":
        return update_bayesian_belief(
            float(args["prior"]),
            args["likelihoods"],
            outcome=args.get("outcome"),
            backend=backend,
        )
    if name == "tetralemma_lint_sunkcost":
        return lint_sunkcost_purchase(
            float(args.get("sunk_spend", 0.0)),
            float(args["future_cost"]),
            float(args["expected_future_value"]),
            opportunity_cost=float(args.get("opportunity_cost", 0.0)),
            cooling_off_threshold=float(args.get("cooling_off_threshold", 500.0)),
            backend=backend,
        )
    if name == "tetralemma_audit_gate":
        return audit_decision_gate(args["bundle"], backend=backend)
    if name == "tetralemma_brier_check":
        pairs = [(float(p[0]), float(p[1])) for p in args["predictions"]]
        return score_brier_calibration(pairs)
    if name == "tetralemma_doctor":
        return run_doctor()
    if name == "tetralemma_ping":
        return ping_raw(backend=backend)
    if name == "tetralemma_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()

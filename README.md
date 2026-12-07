# tetralemma-sunkcost-gate

[![CI](https://github.com/skupriienko/tetralemma-sunkcost-gate/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/tetralemma-sunkcost-gate/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) ![Rust Core](https://img.shields.io/badge/rust-pure%20safe%20core-orange.svg)

Zero-dependency tetralemma decision solver, Bayesian belief updater, sunk-cost fallacy linter, and Brier calibration gate with Pure Safe Rust core.

## Why It Exists & Architecture

Teams and reasoning agents get trapped in binary false dilemmas and sunk-cost escalation when evaluating failing initiatives. `tetralemma-sunkcost-gate` evaluates four-cornered tetralemma options, updates beliefs with Bayesian likelihoods, lints rationale text for sunk-cost fallacies, and enforces Brier calibration checks.

### Module Layout

- `gate.py` — Tetralemma solver, Bayesian belief updater, sunk-cost linter, and Brier calibration gate.
- `rust_core/` — Pure Safe Rust worker with exact pure-Python fallback parity.
- `cli.py` & `mcp_server.py` — 9-subcommand CLI and stdio JSON-RPC 2.0 MCP server.

## Installation

```bash
pip install "git+https://github.com/skupriienko/tetralemma-sunkcost-gate.git"
```

Optional Pure Safe Rust worker build (falls back to exact-parity pure Python automatically if not built):

```bash
cargo build --manifest-path rust/Cargo.toml --release
```

## Quickstart

### CLI

```bash
tetralemma-sunkcost-gate doctor
tetralemma-sunkcost-gate lint-sunkcost --text "We already invested too much to stop."
tetralemma-sunkcost-gate brier-check --input forecasts.json
```

Available CLI subcommands: `solve-tetralemma`, `update-belief`, `lint-sunkcost`, `audit-gate`, `brier-check`, `doctor`, `ping`, `benchmark`, `mcp`.

### Python API

```python
from tetralemma_sunkcost_gate.gate import solve_tetralemma, lint_sunkcost

print(solve_tetralemma("Ship now or rewrite", {"ship": 0.4, "rewrite": 0.5}))
print(lint_sunkcost("We already spent 6 months on this so we must continue."))
```

### MCP Server (Stdio JSON-RPC 2.0)

```json
{
  "mcpServers": {
    "tetralemma-sunkcost-gate": {
      "command": "tetralemma-sunkcost-gate-mcp",
      "args": []
    }
  }
}
```

Exposed MCP tools: `tetralemma_solve`, `tetralemma_update_belief`, `tetralemma_lint_sunkcost`, `tetralemma_audit_gate`, `tetralemma_brier_check`, `tetralemma_doctor`, `tetralemma_ping`, `tetralemma_benchmark`.

All MCP tools communicate over newline-delimited JSON-RPC 2.0 on `stdio` with deterministic outputs and zero external network calls.

## Development & Verification

```bash
pytest -q
cargo test --manifest-path rust/Cargo.toml -q
```

See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## License

Licensed under **Apache-2.0**. See [LICENSE](LICENSE) for details.

# tetralemma

[![Version](https://img.shields.io/badge/version-1.0.1-blue.svg)](https://github.com/skupriienko/tetralemma/releases/tag/v1.0.1) [![CI](https://github.com/skupriienko/tetralemma/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/tetralemma/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) ![Rust Core](https://img.shields.io/badge/rust-pure%20safe%20core-orange.svg)

Stop defending failing bets and false binary dilemmas. `tetralemma` is a zero-dependency decision gate combining a Nagarjuna Catuskoti four-corner solver, a sequential Bayesian log-odds/Brier belief updater, and a forward-EV sunk-cost linter backed by a Pure Safe Rust worker.

## The Problem: Binary False Dilemmas & Sunk-Cost Escalation

Engineering teams and autonomous agents repeatedly fall into two traps when projects stall:
1. **Binary False Dilemmas ("Keep A or Rewrite B")** — forcing a choice between two broken options instead of separating scopes (`Both`) or inverting the shared false premise (`Neither`).
2. **Sunk-Cost Escalation** — pouring more time and money into a negative-EV initiative because of past spend that cannot be recovered.

`tetralemma` replaces gut-feel debate with deterministic scoring: it evaluates constraints across all four Catuskoti corners, updates confidence sequentially via log-odds, and blocks forward spend whenever `expected_future_value - future_cost - opportunity_cost <= 0`.

## Installation

```bash
pip install "git+https://github.com/skupriienko/tetralemma.git"
```

Optional Pure Safe Rust worker build (falls back to exact-parity pure Python automatically if not built):

```bash
cargo build --manifest-path rust/Cargo.toml --release
```

## Quickstart

See below for `tetralemma` details and runnable verification examples.


### CLI

```bash
tetralemma doctor
tetralemma ping
tetralemma lint-sunkcost --sunk-spend 5000 --future-cost 600 --expected-value 400
tetralemma benchmark --iterations 100
```

Available CLI subcommands: `solve-tetralemma`, `update-belief`, `lint-sunkcost`, `audit-gate`, `brier-check`, `doctor`, `ping`, `benchmark`, `mcp`.

### Python API

```python
from tetralemma import (
    TetralemmaConstraint,
    lint_sunkcost_purchase,
    solve_catuskoti_tetralemma,
    update_bayesian_belief,
)

constraints = [
    TetralemmaConstraint(
        id="latency",
        weight=2.0,
        satisfies_a=False,
        satisfies_b=False,
        separable=True,
        invertible=True,
    ).to_dict()
]
print(solve_catuskoti_tetralemma("Keep Monolith", "Rewrite Microservices", constraints))
print(
    update_bayesian_belief(
        0.4, [{"evidence": "canary_ok", "p_e_given_h": 0.85, "p_e_given_not_h": 0.2}]
    )
)
print(lint_sunkcost_purchase(sunk_spend=5000.0, future_cost=600.0, expected_future_value=400.0))
```

See [examples/quickstart.py](examples/quickstart.py) for a runnable end-to-end example.

### MCP Server (Stdio JSON-RPC 2.0)

```json
{
  "mcpServers": {
    "tetralemma": {
      "command": "tetralemma-mcp",
      "args": []
    }
  }
}
```

Exposed MCP tools: `tetralemma_solve`, `tetralemma_update_belief`, `tetralemma_lint_sunkcost`, `tetralemma_audit_gate`, `tetralemma_brier_check`, `tetralemma_doctor`, `tetralemma_ping`, `tetralemma_benchmark`.

All MCP tools communicate over newline-delimited JSON-RPC 2.0 on `stdio` (`protocolVersion: 2026-07-28`) with deterministic outputs and zero external network calls.

## Technical Architecture & Specialist Reference

- **`src/tetralemma/gate.py` & `models.py`**: Typed dataclasses (`TetralemmaConstraint`, `BayesianEvidence`) and high-level decision gates (`solve_catuskoti_tetralemma`, `update_bayesian_belief`, `lint_sunkcost_purchase`, `score_brier_calibration`, `audit_decision_gate`, `run_doctor`).
- **`src/tetralemma/rust_core/`**: Persistent line-delimited JSON stdio worker client (`worker.py`) with `atexit`/`weakref` process cleanup and exact-parity pure-Python fallback (`fallback.py`). Set `TETRALEMMA_DISABLE_RUST=1` to force the Python fallback.
- **`rust/`**: Pure Safe Rust crate `tetralemma_core` (`#![forbid(unsafe_code)]`, zero external dependencies) and `tetralemma-worker` binary.
- **`src/tetralemma/cli.py` & `mcp_server.py`**: 9-subcommand CLI and 8-tool stdio JSON-RPC 2.0 MCP server.
- Full technical contract: [docs/spec.md](docs/spec.md).

## Competitive Comparison Matrix

| Capability | `tetralemma` | `quatrope/scikit-criteria` | `Valdecy/pyDecision` | `pyMCDM/pyMCDM` | `magery-ai/triz-skill` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Nagarjuna Catuskoti 4-corner solver | Built-in (`solve_catuskoti_tetralemma`) | None | None | None | TRIZ 39x39 matrix |
| Sequential Bayesian log-odds / Brier | Built-in (`update_bayesian_belief`) | None | None | None | None |
| Forward-EV sunk-cost linter | Built-in (`lint_sunkcost_purchase`) | None | None | None | None |
| MCDA ranking (AHP / TOPSIS / VIKOR) | No (4-corner weights) | Built-in (pandas/numpy) | Built-in (70+ methods) | Built-in (TOPSIS/SPOTIS) | None |
| Runtime dependencies | Zero (`stdlib` + Safe Rust) | NumPy / SciPy / Pandas | NumPy / SciPy / matplotlib | NumPy / SciPy | Agent skill YAML/MD |
| Stdio MCP server | Built-in (`8` tools) | None | None | None | Skill manifest |

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md) for primary sources including Priest (2010), Belnap FDE, and classical MCDA libraries.


## When NOT to Use

- **Full Multi-Criteria Decision Analysis (MCDA) or Linear Programming**: `tetralemma` scores four Catuskoti corners from boolean constraint satisfaction and weights; it is not an LP/MILP solver.
- **High-Dimensional Bayesian Networks**: `update_bayesian_belief` performs sequential 1D log-odds updates assuming conditionally independent evidence items, not general graphical-model inference.
- **Unquantified Qualitative Decisions**: If you cannot estimate `future_cost` or `expected_future_value`, forward-EV linting will only reflect arbitrary inputs.

## Development & Verification

```bash
pytest -q
cargo test --manifest-path rust/Cargo.toml -q
python examples/quickstart.py
```

See [SECURITY.md](SECURITY.md) for vulnerability reporting and [CHANGELOG.md](CHANGELOG.md) for release history.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Licensed under **Apache-2.0**. See [LICENSE](LICENSE) for details.

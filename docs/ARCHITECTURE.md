# `tetralemma` Architecture

## Overview

`tetralemma` is a zero-dependency decision gate (`dependencies = []`, Python 3.10+) combining a **Nagarjuna Catuskoti four-corner solver**, a **sequential Bayesian log-odds / Brier belief updater**, and a **forward-EV sunk-cost linter**. It is backed by a Pure Safe Rust (`#![forbid(unsafe_code)]`, zero external crates) worker binary (`tetralemma-worker`) with exact-parity pure-Python fallback (`TETRALEMMA_DISABLE_RUST=1`).

The engine exposes a 9-subcommand CLI (`tetralemma`) and an 8-tool stdio JSON-RPC 2.0 MCP server (`tetralemma-mcp`, `protocolVersion: 2026-07-28`) with zero external network calls.

## Dual-Plane System Architecture

```text
  Option A, Option B, Constraints | Bayesian Evidence | Sunk/Future EV
                                    |
                                    v
  +-------------------------------------------------------------------+
  |     Public Surface: CLI (tetralemma) | Python SDK | MCP (8 tools) |
  |  solve-tetralemma | update-belief | lint-sunkcost | audit-gate    |
  |  brier-check | doctor | ping | benchmark | mcp                    |
  +---------------------------------+---------------------------------+
                                    |
                                    v
  +-------------------------------------------------------------------+
  |         Gate Orchestration (src/tetralemma/gate.py + models.py)   |
  |  TetralemmaConstraint  |  BayesianEvidence                        |
  |  solve_catuskoti_tetralemma() | update_bayesian_belief()          |
  |  lint_sunkcost_purchase() | score_brier_calibration()             |
  +---------------------------------+---------------------------------+
                                    |
                  +-----------------+-----------------+
                  v                                   v
  [tetralemma-worker (Safe Rust)]       [rust_core/fallback.py]
  (line-delimited JSON stdio IPC)       (exact 1:1 Python parity)
                  +-----------------+-----------------+
                                    v
         Deterministic JSON Decision Gate Output (0 / non-zero)
```

## Module & Symbol Responsibilities

| Path / Component | Key Symbols | Responsibility |
| :--- | :--- | :--- |
| `src/tetralemma/gate.py` | `solve_catuskoti_tetralemma()`, `update_bayesian_belief()`, `lint_sunkcost_purchase()`, `score_brier_calibration()`, `audit_decision_gate()`, `run_doctor()` | High-level deterministic decision gates orchestrating Catuskoti evaluation, log-odds belief updates, Brier calibration, and forward-EV sunk-cost checks. |
| `src/tetralemma/models.py` | `TetralemmaConstraint`, `BayesianEvidence` | Typed dataclasses representing constraint satisfaction (`satisfies_a`, `satisfies_b`, `separable`, `invertible`, `weight`) and Bayesian likelihood ratios. |
| `src/tetralemma/rust_core/worker.py` | Persistent stdio client | Manages `tetralemma-worker` line-delimited JSON IPC with `atexit`/`weakref` process cleanup. |
| `src/tetralemma/rust_core/fallback.py` | Exact-parity fallback | Pure-Python implementation activated automatically when the Rust binary is absent or `TETRALEMMA_DISABLE_RUST=1`. |
| `rust/` | `tetralemma_core`, `tetralemma-worker` | `#![forbid(unsafe_code)]`, zero external crates Rust core accelerating deterministic scoring. |
| `src/tetralemma/cli.py` | `main()` (`9` subcommands) | Deterministic CLI with `--json` output and exit-code gating. |
| `src/tetralemma/mcp_server.py` | `tetralemma-mcp` (`8` tools) | Newline-delimited JSON-RPC 2.0 stdio MCP server (`protocolVersion: 2026-07-28`). |

## Four-Corner Catuskoti Evaluation Logic

For any binary dilemma *(Option A vs. Option B)* and weighted `TetralemmaConstraint` set, `solve_catuskoti_tetralemma()` scores all four corners instead of forcing a binary choice:

1. **Corner 1 (`A`):** Keep/adopt Option A directly (`satisfies_a == True`).
2. **Corner 2 (`B`):** Adopt Option B directly (`satisfies_b == True`).
3. **Corner 3 (`Both`):** Separate scopes so A and B coexist (`separable == True`).
4. **Corner 4 (`Neither`):** Reject and invert the shared false premise (`invertible == True`).

## Forward-EV Sunk-Cost Gate

`lint_sunkcost_purchase()` strictly ignores `sunk_spend` when evaluating future investment decisions and blocks forward spend whenever:

```text
  expected_future_value - future_cost - opportunity_cost <= 0
```

## AIAG-VDA FMEA Table

| Failure Mode | Potential Effect | Severity | Cause | Occurrence | Detection | Mitigation |
| :--- | :--- | :---: | :--- | :---: | :--- | :--- |
| False binary dilemma forces bad rewrite | Unnecessary migration cost or outage | 8 | Only `A` and `B` evaluated | 4 | `solve_catuskoti_tetralemma()` | Score `Both` (`separable`) and `Neither` (`invertible`) corners |
| Sunk-cost escalation on failing project | Continued negative-EV spend | 9 | Anchoring on unrecoverable past spend | 4 | `lint_sunkcost_purchase()` | Exclude `sunk_spend` from forward-EV inequality |
| Orphaned `tetralemma-worker` process | Subprocess leak after host exit | 6 | Unclosed stdio pipe | 3 | Process finalizer | `atexit` + `weakref` cleanup in `rust_core/worker.py` |
| Uncalibrated confidence probabilities | Overconfident belief updates | 7 | Unchecked prior/likelihood estimates | 3 | `score_brier_calibration()` | Track Brier scores against observed outcomes |
| Rust worker binary unavailable | Runtime failure on Python-only host | 4 | Installed without Cargo build | 4 | Worker probe | Automatic 1:1 pure-Python fallback (`TETRALEMMA_DISABLE_RUST=1`) |

## Operational Boundaries & Non-Goals

- **Not an LP/MILP or Full MCDA Suite:** Evaluates four Catuskoti corners from boolean constraint satisfaction and weights; use **`scikit-criteria`**, **`pyDecision`**, or **`pyMCDM`** for full AHP/TOPSIS/VIKOR ranking.
- **Not a High-Dimensional Bayesian Network Engine:** `update_bayesian_belief()` assumes conditionally independent 1D evidence items, not arbitrary graphical-model inference.
- **Not an Estimator for Unquantified Qualitative Bets:** Forward-EV linting is only as accurate as caller-supplied `future_cost` and `expected_future_value` estimates.

## Verification Strategy

- `pytest -q` (with `-W error` and Hypothesis property tests) validates decision gates and fallback parity.
- `cargo test --manifest-path rust/Cargo.toml -q` verifies the Pure Safe Rust `tetralemma_core` crate.
- `python examples/quickstart.py` and `tetralemma doctor` confirm end-to-end runtime health.
- `ruff check .` (`line-length = 100`) and `mypy` enforce static code hygiene.

## Compatibility & Runtime Matrix

| Environment | Support | Notes |
| :--- | :--- | :--- |
| Python 3.10–3.13 | Primary | Zero third-party runtime dependencies (`dependencies = []`) |
| Rust Worker (`tetralemma-worker`) | Optional | `#![forbid(unsafe_code)]`, zero external crates |
| CLI (`tetralemma`) | Supported | 9 deterministic subcommands |
| MCP (`tetralemma-mcp`) | Supported | 8 stdio JSON-RPC 2.0 tools (`2026-07-28`) |

## Detailed Gate & Parity Notes

- **Sequential Log-Odds Updates:** `update_bayesian_belief()` converts priors to log-odds, accumulates likelihood ratios (`p_e_given_h / p_e_given_not_h`), and maps back to calibrated posterior probabilities.
- **Deterministic Outputs:** Both Rust and pure-Python engines return identical structured JSON across all 9 CLI subcommands and 8 MCP tools.
- **Zero External Network Calls:** Every decision gate executes 100% offline with zero telemetry or LLM API calls.
- **Typed Interfaces:** Ships `py.typed` with typed dataclasses (`TetralemmaConstraint`, `BayesianEvidence`) for clean integration into orchestrators.
- **Apache-2.0 License:** Permissive open-source licensing (`LICENSE`, `NOTICE`) suitable for commercial and research stacks.
- **Lightweight Packaging:** Installs cleanly with `pip install -e .` without pulling NumPy, SciPy, or PyTorch.
- **Deterministic Exit Codes:** Returns clean pass/fail exit statuses suited for CI/CD gates and automated agent loops.
- **Zero Telemetry:** Never transmits decision constraints, priors, or cost estimates outside the local host.
- **Cross-Platform:** Runs identically on Linux, macOS, and Windows developer workstations.
- **Clean Separation of Concerns:** Separates domain logic (`gate.py`, `models.py`) from IPC (`rust_core/worker.py`) and CLI/MCP surfaces.

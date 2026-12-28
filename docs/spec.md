# tetralemma Technical Specification

Version: `1.0.1`  
License: `Apache-2.0`

## 1. Purpose & Scope

`tetralemma` provides deterministic decision-gating primitives to break binary false dilemmas, update beliefs sequentially via Bayesian log-odds, and reject sunk-cost escalation using forward expected value.

## 2. Architecture

- **Pure-Python API (`src/tetralemma/gate.py`, `models.py`)**: Zero-dependency typed dataclasses (`TetralemmaConstraint`, `BayesianEvidence`) and high-level gate functions.
- **Rust-First Dispatch (`src/tetralemma/rust_core/`)**:
  - `worker.py`: Persistent line-delimited JSON stdio client for `tetralemma-worker --worker` with `atexit`/`weakref` cleanup and `TETRALEMMA_DISABLE_RUST` override.
  - `fallback.py`: Pure-Python implementation with exact parity to the Rust core.
- **Pure Safe Rust Core (`rust/src/lib.rs`, `rust/src/main.rs`)**:
  - Crate `tetralemma_core` with `#![forbid(unsafe_code)]`, zero external crate dependencies, custom JSON parser/serializer, and `tetralemma-worker` binary.
- **CLI (`src/tetralemma/cli.py`)**: 9 subcommands (`solve-tetralemma`, `update-belief`, `lint-sunkcost`, `audit-gate`, `brier-check`, `doctor`, `ping`, `benchmark`, `mcp`).
- **MCP Server (`src/tetralemma/mcp_server.py`)**: Stdio JSON-RPC 2.0 server (`protocolVersion: 2026-07-28`, `MAX_STDIN_LINE_BYTES = 4_194_304`) exposing 8 deterministic tools.

## 3. Core Algorithms & Contracts

### 3.1 Catuskoti Tetralemma Solver (`solve_catuskoti_tetralemma`)
Evaluates constraints (`weight`, `satisfies_a`, `satisfies_b`, `separable`, `invertible`) across four corners:
- `A`: Commit purely to Option A.
- `B`: Commit purely to Option B.
- `Both`: Structured temporal/spatial separation of A and B (with `-0.05` penalty when neither A nor B satisfies all weight).
- `Neither`: Invert shared false premise and reframe problem space (with `+0.10` boost when any constraint blocks both A and B).

Corners are scored in `[0.0, 1.0]` (rounded to 4 decimal places) and sorted by `(-score, corner)`.

### 3.2 Sequential Bayesian Belief Updater (`update_bayesian_belief`)
Clamps `prior` to `[1e-6, 1 - 1e-6]`, converts to log-odds `ln(p / (1 - p))`, and adds `ln(p_e_given_h / p_e_given_not_h)` for each evidence item. Optionally computes Brier score `(posterior - outcome)^2` when `outcome` is provided.

### 3.3 Sunk-Cost Forward-EV Linter (`lint_sunkcost_purchase`)
Ignores `sunk_spend` in forward calculations:
- `forward_net_value = expected_future_value - future_cost - opportunity_cost`
- Verdicts:
  - `abort_sunk_cost` if `forward_net_value <= 0`
  - `cool_off_review` if `forward_net_value > 0` and `future_cost >= cooling_off_threshold`
  - `proceed_forward_ev` if `forward_net_value > 0` and `future_cost < cooling_off_threshold`

### 3.4 Brier Calibration (`score_brier_calibration`)
Computes mean squared error over `(probability, outcome)` pairs; `ok: true` when `mean_brier < 0.25`.

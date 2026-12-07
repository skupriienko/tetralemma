# tetralemma-sunkcost-gate

Zero-dependency Nagarjuna Catuskoti tetralemma solver, sequential Bayesian log-odds & Brier-calibrated belief updater, and sunk-cost fallacy purchase linter with a Pure Safe Rust (`#![forbid(unsafe_code)]`) worker core, 9-command CLI, and 8-tool MCP server (`protocolVersion 2026-07-28`).

## Features

1. **`solve_catuskoti_tetralemma`**: Expands binary Option A vs Option B deadlocks across 4 corners (`A`, `B`, `Both` via TRIZ separation, `Neither` via premise inversion) with constraint scoring.
2. **`update_bayesian_belief`**: Sequential log-odds belief updater with Brier calibration scoring.
3. **`lint_sunkcost_purchase`**: Ignores historical sunk spend, computes forward expected net value against opportunity cost, and enforces cooling-off thresholds.

## CLI (9 Subcommands)

```bash
tetralemma-sunkcost-gate solve-tetralemma tetralemma.json
tetralemma-sunkcost-gate update-belief belief.json
tetralemma-sunkcost-gate lint-sunkcost --sunk-spend 5000 --future-cost 600 --expected-value 400
tetralemma-sunkcost-gate audit-gate bundle.json
tetralemma-sunkcost-gate brier-check predictions.json
tetralemma-sunkcost-gate doctor
tetralemma-sunkcost-gate ping
tetralemma-sunkcost-gate benchmark --iterations 200
tetralemma-sunkcost-gate mcp
```

## MCP Server (8 Tools)

Protocol version `2026-07-28`, stdio JSON-RPC 2.0 with a 4 MiB per-line stdin guard:
- `tetralemma_solve`
- `tetralemma_update_belief`
- `tetralemma_lint_sunkcost`
- `tetralemma_audit_gate`
- `tetralemma_brier_check`
- `tetralemma_doctor`
- `tetralemma_ping`
- `tetralemma_benchmark`

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

# Changelog

All notable changes to this project will be documented in this file.

## [1.0.2] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [1.0.1] - 2026-12-08

### Changed
- Renamed package and CLI/MCP entrypoints from `tetralemma-sunkcost-gate` to `tetralemma` (`src/tetralemma`, `tetralemma`, `tetralemma-mcp`).
- Updated `pyproject.toml` with pain-first description, updated `[project.urls]`, and `[tool.setuptools.package-data]` for `tetralemma`.
- Updated `README.md` with version badge (`1.0.1`), pain-first overview, verified CLI/Python/MCP examples, `Technical Architecture & Specialist Reference`, `When NOT to Use`, and `Maintainer` section.
- Patch-bumped version to `1.0.1` across `pyproject.toml`, `rust/Cargo.toml`, `src/tetralemma/__init__.py`, `src/tetralemma/gate.py`, `src/tetralemma/mcp_server.py`, and `src/tetralemma/rust_core/fallback.py`.

### Added
- Added `docs/spec.md` technical specification.
- Added `examples/quickstart.py` end-to-end runnable example.

## [1.0.0] - 2026-12-07

### Added
- Initial release with Catuskoti tetralemma solver, sequential Bayesian log-odds/Brier belief updater, sunk-cost forward-EV linter, Pure Safe Rust worker (`tetralemma_core`), 9-subcommand CLI, and stdio JSON-RPC 2.0 MCP server.

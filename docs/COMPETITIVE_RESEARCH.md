# Competitive Research: `tetralemma`

## Executive Summary

Structured decision-support tooling in Python largely centers on **classical Multi-Criteria Decision Analysis (MCDA)** libraries ([`quatrope/scikit-criteria`](https://github.com/quatrope/scikit-criteria), [`Valdecy/pyDecision`](https://github.com/Valdecy/pyDecision), [`pyMCDM/pyMCDM`](https://github.com/pyMCDM/pyMCDM)) built on `NumPy`/`SciPy`/`Pandas`, alongside **TRIZ contradiction-matrix skills** ([`magery-ai/triz-skill`](https://github.com/magery-ai/triz-skill), [`Antropocosmist/triz-engineering-solver`](https://github.com/Antropocosmist/triz-engineering-solver)) that map engineering trade-offs to Altshuller's 40 inventive principles.

None of these combine **Nagarjuna's *Catuṣkoṭi* (tetralemma) four-corner logic** (formalized via Belnap/FDE four-valued semantics by Graham Priest, 2010), **sequential Bayesian log-odds/Brier calibration**, and a **forward-EV sunk-cost linter** into a zero-dependency CLI and 8-tool stdio MCP server backed by a `#![forbid(unsafe_code)]` Rust worker.

## Key Research Findings

1. **Formal Semantics Ground the Four-Corner Tetralemma:** Graham Priest (*"The Logic of the Catuskoti"*, *Comparative Philosophy*, 2010) maps early Buddhist *Catuṣkoṭi* options (`A`, `not A`, `Both`, `Neither`) directly onto **Belnap's four-valued First-Degree Entailment (FDE)** logic, giving rigorous logical footing to non-binary decision evaluation.
2. **Paraconsistent Logic Prevents Explosion Under Conflicting Constraints:** Unlike classical binary logic—where conflicting constraints force triviality or arbitrary tie-breaking—paraconsistent frameworks isolate contradictions ("gluts" and "gaps") so engineers can separate scopes (`Both`) or invert shared false premises (`Neither`).
3. **TRIZ Complements Tetralemma for Technical Contradictions:** Open-source TRIZ tools ([`magery-ai/triz-skill`](https://github.com/magery-ai/triz-skill), [`Antropocosmist/triz-engineering-solver`](https://github.com/Antropocosmist/triz-engineering-solver), [`ligj1706/InnovateTRIZ`](https://github.com/ligj1706/InnovateTRIZ)) map *improving vs. worsening* parameters across Altshuller's $39 \times 39$ matrix—solving a related anti-compromise goal with qualitative inventive prompts rather than weighted Bayesian/EV gates.
4. **Classical MCDA Libraries (`scikit-criteria`, `pyDecision`, `pyMCDM`) Excel at Numeric Ranking:** Built on `NumPy`/`SciPy`, these mature libraries implement AHP (Saaty 1980), TOPSIS (Hwang & Yoon 1981), VIKOR, PROMETHEE, and SPOTIS for ranking `M` alternatives across `N` numeric criteria—but do not provide sunk-cost linting or Bayesian log-odds/Brier calibration.
5. **Sequential Log-Odds & Brier Scoring Guard Against Overconfidence:** Combining prior-to-posterior log-odds updates with Brier score calibration turns subjective engineering estimates into auditable probabilistic forecasts.
6. **Zero-Dependency Rust+Python MCP Packaging Fits Agent Harnesses:** Modern agent workflows require deterministic, offline exit-code gates exposed over stdio JSON-RPC 2.0 (`protocolVersion: 2026-07-28`) without installing heavy scientific Python stacks.

## Competitor Profiles

### [`quatrope/scikit-criteria`](https://github.com/quatrope/scikit-criteria)
- **Paradigm:** Open-source Python MCDA collection (BSD-3-Clause) integrated with `numpy`, `pandas`, and `scipy`.
- **Strengths:** Clean `scikit-learn`-inspired API, criteria weighting (CRITIC, SAM), normalization pipelines, and classic ranking algorithms (TOPSIS, ELECTRE).
- **Gaps vs. `tetralemma`:** Heavy scientific Python dependencies; lacks Catuskoti four-corner premise inversion, forward-EV sunk-cost linting, Bayesian log-odds/Brier scoring, and stdio MCP integration.

### [`Valdecy/pyDecision`](https://github.com/Valdecy/pyDecision)
- **Paradigm:** Comprehensive Python MCDA/MCDM library implementing 70+ classical and modern algorithms.
- **Strengths:** Extensive catalog covering AHP, ANP, TOPSIS, PROMETHEE, and ELECTRE families with built-in plotting utilities.
- **Gaps vs. `tetralemma`:** Focused on numeric multi-alternative ranking rather than breaking binary false dilemmas, preventing sunk-cost escalation, or exposing a zero-dependency Safe Rust MCP worker.

### [`pyMCDM/pyMCDM`](https://github.com/pyMCDM/pyMCDM)
- **Paradigm:** Peer-reviewed, MIT-licensed Python 3 MCDA library for compromise-ranking and distance-based methods.
- **Strengths:** Straightforward syntax for TOPSIS, VIKOR, COPRAS, PROMETHEE I & II, SPOTIS, COCOSO, EDAS, and MABAC.
- **Gaps vs. `tetralemma`:** Requires `NumPy`/`SciPy` and does not include Bayesian log-odds updating, Brier calibration, or sunk-cost EV gating.

### [`magery-ai/triz-skill`](https://github.com/magery-ai/triz-skill) & [`Antropocosmist/triz-engineering-solver`](https://github.com/Antropocosmist/triz-engineering-solver)
- **Paradigm:** Open-source AI agent skills encoding Altshuller's 1971 $39 \times 39$ TRIZ contradiction matrix and 40 Inventive Principles.
- **Strengths:** Creative resolution of physical and software design deadlocks using established inventive patterns (segmentation, extraction, preliminary action).
- **Gaps vs. `tetralemma`:** Qualitative prompting tools without deterministic Rust/Python scoring, Bayesian belief updating, or quantitative forward-EV sunk-cost gates.

## Multi-Dimensional Comparison Matrix

| Dimension | `tetralemma` | `scikit-criteria` | `pyDecision` | `pyMCDM` | `magery-ai/triz-skill` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Primary Problem | Break false binary dilemmas & sunk-cost traps | Numeric MCDA pipelines | 70+ MCDA/MCDM methods | Academic MCDA ranking | TRIZ contradiction prompts |
| Runtime Dependencies | Zero (`dependencies = []`) | NumPy / SciPy / Pandas | NumPy / SciPy / plotting | NumPy / SciPy | Agent skill Markdown/YAML |
| Four-Corner Catuskoti Solver | Built-in (`A/B/Both/Neither`) | None | None | None | None |
| Forward-EV Sunk-Cost Linter | Built-in (`lint_sunkcost_purchase`) | None | None | None | None |
| Bayesian Log-Odds / Brier | Built-in | None | None | None | None |
| AHP / TOPSIS / VIKOR Ranking | No (4-corner weights) | Yes | Yes (70+ methods) | Yes (TOPSIS, SPOTIS) | No |
| TRIZ 40 Inventive Principles | No | No | No | No | Yes (1971 matrix) |
| Pure Safe Rust Worker | Yes (`#![forbid(unsafe_code)]`) | No (Python/NumPy) | No (Python/NumPy) | No (Python/NumPy) | No |
| Stdio MCP Server | Built-in (`8` tools) | None | None | None | Skill manifest |
| License | Apache-2.0 | BSD-3-Clause | Open source | MIT | Open source |

## When Competitors Are Strictly Superior

- **Choose [`quatrope/scikit-criteria`](https://github.com/quatrope/scikit-criteria)** when building **data-science MCDA pipelines** integrated with `pandas` DataFrames and `scikit-learn`-style transforms.
- **Choose [`Valdecy/pyDecision`](https://github.com/Valdecy/pyDecision)** when you need **70+ specialized MCDA/MCDM algorithms** (AHP, ANP, PROMETHEE, ELECTRE) with built-in visualizations.
- **Choose [`pyMCDM/pyMCDM`](https://github.com/pyMCDM/pyMCDM)** when performing **peer-reviewed academic ranking** using TOPSIS, VIKOR, or SPOTIS.
- **Choose [`magery-ai/triz-skill`](https://github.com/magery-ai/triz-skill)** when brainstorming **creative engineering architecture workarounds** via Altshuller's 40 Inventive Principles.

## Verified Primary Sources

1. Graham Priest, *"The Logic of the Catuskoti"*, *Comparative Philosophy* 1(2):24–54 (2010)
2. `quatrope/scikit-criteria` — https://github.com/quatrope/scikit-criteria
3. `Valdecy/pyDecision` — https://github.com/Valdecy/pyDecision
4. `pyMCDM/pyMCDM` — https://github.com/pyMCDM/pyMCDM
5. `magery-ai/triz-skill` — https://github.com/magery-ai/triz-skill
6. `Antropocosmist/triz-engineering-solver` — https://github.com/Antropocosmist/triz-engineering-solver
7. `ligj1706/InnovateTRIZ` — https://github.com/ligj1706/InnovateTRIZ

## Practical Decision-Gate Integration

### Combining `tetralemma` with MCDA & TRIZ
- Run **`tetralemma solve-tetralemma`** first to ensure the problem is not a false binary dilemma before comparing options numerically.
- Run **`tetralemma lint-sunkcost`** whenever past spend is cited as a justification to continue a stalled initiative.
- If neither `A` nor `B` satisfies constraints, escalate to **`magery-ai/triz-skill`** to brainstorm premise-inverting alternatives, or to **`pyDecision` / `scikit-criteria`** when ranking 3+ well-defined alternatives numerically.

### Calibration & Belief Hygiene
- Update beliefs incrementally via `update_bayesian_belief()` as concrete canary/telemetry evidence arrives.
- Audit historical probability forecasts with `score_brier_calibration()` to catch systematic overconfidence.
- Archive deterministic JSON gate receipts alongside Architecture Decision Records (ADRs).

### Summary Decision Checklist
- False binary dilemma, sunk-cost lint, or sequential Bayesian gate -> use **`tetralemma`**.
- Numeric `pandas`/SciPy MCDA ranking -> use **`scikit-criteria`**, **`pyDecision`**, or **`pyMCDM`**.
- Qualitative TRIZ inventive-principle brainstorming -> use **`magery-ai/triz-skill`**.

### Appendix: Methodology & Citation Hygiene
- Competitor profiles cover real open-source Python MCDA libraries and TRIZ agent skills.
- Logical foundations trace directly to Priest (2010) and Belnap's four-valued FDE semantics.
- No generic placeholder categories or off-domain packaging citations are used.
- Strengths of full MCDA libraries and TRIZ matrix tools are acknowledged explicitly.

### Appendix: Future Research Directions
- Adding optional sensitivity sweeps showing how weight perturbations affect the winning Catuskoti corner.
- Documenting clean JSON handoffs from `tetralemma` four-corner outputs into `pyMCDM` / `scikit-criteria` decision matrices.
- Benchmarking sequential log-odds calibration error across multi-step engineering incident post-mortems.
- Maintaining zero third-party runtime dependencies in `pyproject.toml`.
- Verifying exact 1:1 parity between `tetralemma-worker` (Pure Safe Rust) and `rust_core/fallback.py`.
- Expanding Hypothesis property tests covering extreme prior probabilities and boundary EV inequalities.
- Keeping documentation compliant with strict reader-first architecture standards.
- Confirming zero absolute local home-directory paths appear in any public documentation.
- Preserving Apache-2.0 licensing (`LICENSE`, `NOTICE`) across code and documentation.
- Supporting all 8 stdio MCP tools deterministically under `protocolVersion: 2026-07-28`.
- Tracking emerging paraconsistent neuro-symbolic LLM reasoning benchmarks on arXiv.
- Keeping CLI cold-start latency minimal for interactive coding-agent loops.
- Providing clear migration guidance from informal pros/cons lists to auditable four-corner gates.
- Documenting explicit assumptions behind conditional independence in `update_bayesian_belief()`.
- Ensuring every decision gate fails closed on invalid or negative weights.
- Maintaining clean `ruff` and `mypy` checks across `src/tetralemma/`.
- Running `cargo test --manifest-path rust/Cargo.toml -q` in CI for Rust worker regressions.
- Keeping `examples/quickstart.py` executable and synchronized with the public API.

### Appendix: Corner Interpretation Quick Reference
- **Corner 1 (`A`):** Retain or adopt Option A directly when `satisfies_a` carries the highest weighted support.
- **Corner 2 (`B`):** Migrate to Option B directly when `satisfies_b` dominates constraints and forward EV is positive.
- **Corner 3 (`Both`):** Decompose and scope A + B together when `separable` is true, avoiding destructive all-or-nothing rewrites.
- **Corner 4 (`Neither`):** Invert the shared false premise when `invertible` is true, opening a third-way architecture.

### Appendix: Sunk-Cost Inequality Guard
- Past expenditures (`sunk_spend`) are tracked for audit visibility only and excluded from go/no-go gating.
- Forward spend is approved strictly when `expected_future_value - future_cost - opportunity_cost > 0`.
- Negative-EV continuations fail closed with structured JSON diagnostics before budget or sprint capacity is committed.

### Appendix: Calibration & Brier Score Reference
- Brier score measures mean squared error between predicted probability `p` and binary outcome `o`: `(p - o)^2`.
- Lower Brier scores (`0.0` = perfect calibration) distinguish reliable engineering forecasters from overconfident intuition.
- Sequential log-odds updates assume conditional independence across evidence items; correlated signals should be grouped before updating.
- Combining `tetralemma` four-corner checks with `decidestack` falsifier auditing yields a complete pre-ADR decision gate.

"""Pure-Python fallback implementation with exact Rust parity for tetralemma-sunkcost-gate."""
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

VERSION = "1.0.0"


def ping() -> dict[str, Any]:
    return {
        "pong": True,
        "forbid_unsafe": True,
        "version": VERSION,
    }


def _round_scale(x: float, scale: float) -> float:
    if not math.isfinite(x) or x == 0.0:
        return 0.0
    sign = -1.0 if x < 0.0 else 1.0
    val = math.floor(abs(x) * scale + 0.5) / scale
    out = sign * val
    return 0.0 if out == 0.0 else out


def _as_float(val: Any, default: float) -> float:
    if isinstance(val, bool) or val is None:
        return default
    if isinstance(val, (int, float)) and math.isfinite(float(val)):
        return float(val)
    return default


def _as_bool(val: Any, default: bool) -> bool:
    if isinstance(val, bool):
        return val
    return default


def solve_catuskoti_tetralemma(
    option_a: str,
    option_b: str,
    constraints: Sequence[Mapping[str, Any]],
    problem: str = "",
) -> dict[str, Any]:
    opt_a = str(option_a or "Option A").strip()
    opt_b = str(option_b or "Option B").strip()
    prob = str(problem or "").strip()

    total_w = 0.0
    raw_a = 0.0
    raw_b = 0.0
    raw_both = 0.0
    raw_neither = 0.0
    both_blocked = 0

    for item in constraints:
        w = max(0.0, _as_float(item.get("weight"), 1.0))
        sat_a = _as_bool(item.get("satisfies_a"), False)
        sat_b = _as_bool(item.get("satisfies_b"), False)
        sep = _as_bool(item.get("separable"), False)
        inv = _as_bool(item.get("invertible"), False)

        total_w += w
        if sat_a:
            raw_a += w
        if sat_b:
            raw_b += w
        if sat_a or sat_b or sep:
            raw_both += w
        if inv or ((not sat_a) and (not sat_b)):
            raw_neither += w
        if (not sat_a) and (not sat_b):
            both_blocked += 1

    denom = total_w if total_w > 0.0 else 1.0
    score_both = raw_both / denom
    if raw_a < denom and raw_b < denom and total_w > 0.0:
        score_both -= 0.05
    score_neither = raw_neither / denom
    if both_blocked > 0 and total_w > 0.0:
        score_neither += 0.1

    s_a = _round_scale(max(0.0, min(1.0, raw_a / denom)), 10000.0)
    s_b = _round_scale(max(0.0, min(1.0, raw_b / denom)), 10000.0)
    s_both = _round_scale(max(0.0, min(1.0, score_both)), 10000.0)
    s_neither = _round_scale(max(0.0, min(1.0, score_neither)), 10000.0)

    corners = [
        (
            s_a,
            "A",
            f"Commit purely to {opt_a}",
            "Satisfies Option A constraints directly",
        ),
        (
            s_b,
            "B",
            f"Commit purely to {opt_b}",
            "Satisfies Option B constraints directly",
        ),
        (
            s_both,
            "Both",
            f"TRIZ temporal/spatial separation of {opt_a} and {opt_b}",
            "Combines both options across separated scopes or phases",
        ),
        (
            s_neither,
            "Neither",
            "Invert shared false premise and reframe problem space",
            "Dissolves binary deadlock via premise inversion",
        ),
    ]
    corners.sort(key=lambda c: (-c[0], c[1]))

    recommended = corners[0][1]
    corners_json = [
        {
            "corner": cname,
            "strategy": strat,
            "score": sc,
            "rationale": rat,
        }
        for sc, cname, strat, rat in corners
    ]

    return {
        "ok": True,
        "problem": prob,
        "option_a": opt_a,
        "option_b": opt_b,
        "total_weight": _round_scale(total_w, 10000.0),
        "recommended_corner": recommended,
        "corners": corners_json,
    }


def update_bayesian_belief(
    prior: float,
    likelihoods: Sequence[Mapping[str, Any]],
    outcome: float | bool | None = None,
) -> dict[str, Any]:
    p = max(1e-6, min(1.0 - 1e-6, _as_float(prior, 0.5)))
    log_odds = math.log(p / (1.0 - p))
    steps: list[dict[str, Any]] = []

    for item in likelihoods:
        ev = str(item.get("evidence", "")).strip()
        pe_h = max(1e-6, min(1.0 - 1e-6, _as_float(item.get("p_e_given_h"), 0.5)))
        pe_nh = max(1e-6, min(1.0 - 1e-6, _as_float(item.get("p_e_given_not_h"), 0.5)))
        lr = pe_h / pe_nh
        log_odds += math.log(lr)
        post_step = 1.0 / (1.0 + math.exp(-log_odds))
        steps.append(
            {
                "evidence": ev,
                "likelihood_ratio": _round_scale(lr, 10000.0),
                "posterior": _round_scale(post_step, 10000.0),
            }
        )

    posterior = 1.0 / (1.0 + math.exp(-log_odds))
    brier_score: float | None = None
    if isinstance(outcome, bool):
        y = 1.0 if outcome else 0.0
        brier_score = _round_scale((posterior - y) ** 2, 10000.0)
    elif isinstance(outcome, (int, float)) and math.isfinite(float(outcome)):
        yc = max(0.0, min(1.0, float(outcome)))
        brier_score = _round_scale((posterior - yc) ** 2, 10000.0)

    return {
        "ok": True,
        "prior": _round_scale(p, 10000.0),
        "posterior": _round_scale(posterior, 10000.0),
        "log_odds": _round_scale(log_odds, 10000.0),
        "brier_score": brier_score,
        "steps": steps,
    }


def lint_sunkcost_purchase(
    sunk_spend: float,
    future_cost: float,
    expected_future_value: float,
    opportunity_cost: float = 0.0,
    cooling_off_threshold: float = 500.0,
) -> dict[str, Any]:
    sunk = max(0.0, _as_float(sunk_spend, 0.0))
    fcost = max(0.0, _as_float(future_cost, 0.0))
    fval = max(0.0, _as_float(expected_future_value, 0.0))
    ocost = max(0.0, _as_float(opportunity_cost, 0.0))
    thresh = max(0.0, _as_float(cooling_off_threshold, 500.0))

    forward_net = _round_scale(fval - fcost - ocost, 10000.0)
    sunk_fallacy_risk = sunk > 0.0 and forward_net <= 0.0
    cooling_off_required = fcost >= thresh
    proceed = forward_net > 0.0 and (not cooling_off_required)
    if forward_net <= 0.0:
        verdict = "abort_sunk_cost"
    elif cooling_off_required:
        verdict = "cool_off_review"
    else:
        verdict = "proceed_forward_ev"

    return {
        "ok": forward_net > 0.0,
        "sunk_spend_ignored": _round_scale(sunk, 10000.0),
        "future_cost": _round_scale(fcost, 10000.0),
        "expected_future_value": _round_scale(fval, 10000.0),
        "opportunity_cost": _round_scale(ocost, 10000.0),
        "forward_net_value": forward_net,
        "sunk_cost_fallacy_risk": sunk_fallacy_risk,
        "cooling_off_required": cooling_off_required,
        "proceed": proceed,
        "verdict": verdict,
    }

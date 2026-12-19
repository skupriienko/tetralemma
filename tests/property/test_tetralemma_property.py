"""Property-based tests (Hypothesis) verifying Rust/Python parity."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from tetralemma import (
    lint_sunkcost_purchase,
    solve_catuskoti_tetralemma,
    update_bayesian_belief,
)


@given(
    constraints=st.lists(
        st.fixed_dictionaries(
            {
                "id": st.sampled_from(["c1", "c2", "c3"]),
                "weight": st.floats(
                    min_value=0.1, max_value=10.0, allow_nan=False, allow_infinity=False
                ),
                "satisfies_a": st.booleans(),
                "satisfies_b": st.booleans(),
                "separable": st.booleans(),
                "invertible": st.booleans(),
            }
        ),
        min_size=0,
        max_size=5,
    )
)
@settings(max_examples=40, deadline=None)
def test_property_tetralemma_parity(constraints: list[dict[str, object]]) -> None:
    r_res = solve_catuskoti_tetralemma("A", "B", constraints, backend="rust")
    p_res = solve_catuskoti_tetralemma("A", "B", constraints, backend="python")
    assert r_res == p_res
    assert len(r_res["corners"]) == 4


@given(
    prior=st.floats(min_value=0.05, max_value=0.95, allow_nan=False, allow_infinity=False),
    sunk=st.floats(min_value=0.0, max_value=10000.0, allow_nan=False, allow_infinity=False),
    fcost=st.floats(min_value=0.0, max_value=2000.0, allow_nan=False, allow_infinity=False),
    fval=st.floats(min_value=0.0, max_value=2000.0, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=40, deadline=None)
def test_property_bayes_and_sunkcost_parity(
    prior: float, sunk: float, fcost: float, fval: float
) -> None:
    liks = [{"evidence": "e1", "p_e_given_h": 0.7, "p_e_given_not_h": 0.3}]
    assert update_bayesian_belief(prior, liks, backend="rust") == update_bayesian_belief(
        prior, liks, backend="python"
    )
    r_s = lint_sunkcost_purchase(sunk, fcost, fval, backend="rust")
    p_s = lint_sunkcost_purchase(sunk, fcost, fval, backend="python")
    assert r_s == p_s
    # Changing sunk_spend never changes forward_net_value or proceed!
    r_zero = lint_sunkcost_purchase(0.0, fcost, fval, backend="rust")
    assert r_s["forward_net_value"] == r_zero["forward_net_value"]
    assert r_s["proceed"] == r_zero["proceed"]

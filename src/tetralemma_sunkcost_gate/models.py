"""Typed data models for tetralemma-sunkcost-gate."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class TetralemmaConstraint:
    """A decision constraint evaluated across Nagarjuna's 4 Catuskoti corners."""

    id: str
    weight: float = 1.0
    satisfies_a: bool = False
    satisfies_b: bool = False
    separable: bool = False
    invertible: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class BayesianEvidence:
    """Likelihood pair for sequential log-odds Bayesian belief updating."""

    evidence: str
    p_e_given_h: float
    p_e_given_not_h: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

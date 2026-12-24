"""Definicao de um feature flag: interruptor geral, rollout percentual,
regras de segmentacao, e variantes opcionais (teste A/B multivariado).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .rules import TargetingRule


class InvalidVariantWeightsError(ValueError):
    pass


@dataclass
class FeatureFlag:
    key: str
    enabled: bool = True
    rollout_percentage: float = 0.0
    targeting_rules: list[TargetingRule] = field(default_factory=list)
    variants: dict[str, float] = field(default_factory=dict)  # nome -> peso (soma 100)

    def __post_init__(self) -> None:
        if not (0.0 <= self.rollout_percentage <= 100.0):
            raise ValueError("rollout_percentage deve estar entre 0 e 100")
        if self.variants and abs(sum(self.variants.values()) - 100.0) > 1e-6:
            raise InvalidVariantWeightsError("os pesos das variantes devem somar 100")

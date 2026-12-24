"""Regras de segmentacao: avaliam atributos do contexto do usuario (pais,
plano, versao do app etc.) para forcar um flag ligado independente do
rollout percentual -- usado para liberar para QA, beta testers ou um
pais especifico antes do rollout geral.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


class UnknownOperatorError(ValueError):
    pass


@dataclass(frozen=True)
class TargetingRule:
    attribute: str
    operator: str  # eq, in, gt, lt
    value: Any

    def matches(self, context: dict) -> bool:
        if self.attribute not in context:
            return False
        actual = context[self.attribute]
        if self.operator == "eq":
            return actual == self.value
        if self.operator == "in":
            return actual in self.value
        if self.operator == "gt":
            return actual > self.value
        if self.operator == "lt":
            return actual < self.value
        raise UnknownOperatorError(f"operador desconhecido: '{self.operator}'")


def all_rules_match(rules: list[TargetingRule], context: dict) -> bool:
    return all(rule.matches(context) for rule in rules)

"""Decide se um flag esta ligado para um usuario especifico, e com qual
variante -- a ordem de precedencia e: interruptor geral > regra de
segmentacao > rollout percentual (por hash consistente) > variante.
"""
from __future__ import annotations

from dataclasses import dataclass

from .flag import FeatureFlag
from .hashing import stable_bucket
from .rules import all_rules_match


@dataclass(frozen=True)
class EvaluationResult:
    enabled: bool
    variant: str | None
    reason: str


def evaluate_flag(flag: FeatureFlag, user_id: str, context: dict | None = None) -> EvaluationResult:
    context = context or {}

    if not flag.enabled:
        return EvaluationResult(False, None, "flag_disabled")

    if flag.targeting_rules and all_rules_match(flag.targeting_rules, context):
        variant = _pick_variant(flag, user_id) if flag.variants else None
        return EvaluationResult(True, variant, "targeting_rule_matched")

    bucket = stable_bucket(user_id, flag.key)
    if bucket >= flag.rollout_percentage:
        return EvaluationResult(False, None, "not_in_rollout")

    variant = _pick_variant(flag, user_id) if flag.variants else None
    return EvaluationResult(True, variant, "in_rollout")


def _pick_variant(flag: FeatureFlag, user_id: str) -> str:
    bucket = stable_bucket(user_id, f"{flag.key}:variant")
    cumulative = 0.0
    for name, weight in flag.variants.items():
        cumulative += weight
        if bucket < cumulative:
            return name
    return next(reversed(flag.variants))  # protecao contra erro de arredondamento

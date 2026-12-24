"""Servico de feature flags com rollout percentual por hash consistente,
regras de segmentacao e variantes multivariadas."""

from .evaluator import EvaluationResult, evaluate_flag
from .flag import FeatureFlag, InvalidVariantWeightsError
from .hashing import stable_bucket
from .rules import TargetingRule
from .storage import FlagNotFoundError, FlagRepository

__all__ = [
    "EvaluationResult", "evaluate_flag",
    "FeatureFlag", "InvalidVariantWeightsError",
    "stable_bucket",
    "TargetingRule",
    "FlagNotFoundError", "FlagRepository",
]

"""API REST (FastAPI) do servico de feature flags."""
from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .evaluator import evaluate_flag
from .flag import FeatureFlag, InvalidVariantWeightsError
from .rules import TargetingRule
from .storage import FlagNotFoundError, FlagRepository

app = FastAPI(title="Feature Flag Service", version="1.0.0")
_repository = FlagRepository(os.environ.get("FEATURE_FLAGS_DB", ":memory:"))


class TargetingRuleIn(BaseModel):
    attribute: str
    operator: str
    value: object


class FlagIn(BaseModel):
    enabled: bool = True
    rollout_percentage: float = 0.0
    targeting_rules: list[TargetingRuleIn] = []
    variants: dict[str, float] = {}


class EvaluateRequest(BaseModel):
    user_id: str
    context: dict = {}


@app.put("/flags/{key}")
def upsert_flag(key: str, payload: FlagIn) -> dict[str, str]:
    try:
        flag = FeatureFlag(
            key=key, enabled=payload.enabled, rollout_percentage=payload.rollout_percentage,
            targeting_rules=[TargetingRule(r.attribute, r.operator, r.value) for r in payload.targeting_rules],
            variants=payload.variants,
        )
    except InvalidVariantWeightsError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    _repository.save(flag)
    return {"status": "ok"}


@app.get("/flags/{key}/evaluate")
def evaluate(key: str, user_id: str) -> dict:
    try:
        flag = _repository.get(key)
    except FlagNotFoundError:
        raise HTTPException(status_code=404, detail="flag nao encontrado")
    result = evaluate_flag(flag, user_id)
    return {"enabled": result.enabled, "variant": result.variant, "reason": result.reason}


@app.post("/flags/{key}/evaluate")
def evaluate_with_context(key: str, payload: EvaluateRequest) -> dict:
    try:
        flag = _repository.get(key)
    except FlagNotFoundError:
        raise HTTPException(status_code=404, detail="flag nao encontrado")
    result = evaluate_flag(flag, payload.user_id, payload.context)
    return {"enabled": result.enabled, "variant": result.variant, "reason": result.reason}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

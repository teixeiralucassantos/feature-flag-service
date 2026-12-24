"""Hash consistente: mapeia (usuario, flag) para um balde de 0 a 99,
sempre o mesmo para o mesmo par -- a base de um rollout percentual
estavel (o mesmo usuario nao "pisca" dentro e fora do flag a cada
avaliacao).
"""
from __future__ import annotations

import hashlib


def stable_bucket(user_id: str, salt: str) -> int:
    digest = hashlib.sha256(f"{salt}:{user_id}".encode("utf-8")).hexdigest()
    return int(digest, 16) % 100

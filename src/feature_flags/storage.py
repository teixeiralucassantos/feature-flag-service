"""Persistencia dos flags em SQLite."""
from __future__ import annotations

import json
import sqlite3

from .flag import FeatureFlag
from .rules import TargetingRule

_SCHEMA = """
CREATE TABLE IF NOT EXISTS flags (
    key TEXT PRIMARY KEY,
    enabled INTEGER NOT NULL,
    rollout_percentage REAL NOT NULL,
    targeting_rules TEXT NOT NULL,
    variants TEXT NOT NULL
);
"""


class FlagNotFoundError(KeyError):
    pass


class FlagRepository:
    def __init__(self, db_path: str = ":memory:"):
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def save(self, flag: FeatureFlag) -> None:
        rules_json = json.dumps([
            {"attribute": r.attribute, "operator": r.operator, "value": r.value} for r in flag.targeting_rules
        ])
        self._conn.execute(
            """INSERT INTO flags (key, enabled, rollout_percentage, targeting_rules, variants)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(key) DO UPDATE SET
                 enabled=excluded.enabled, rollout_percentage=excluded.rollout_percentage,
                 targeting_rules=excluded.targeting_rules, variants=excluded.variants""",
            (flag.key, int(flag.enabled), flag.rollout_percentage, rules_json, json.dumps(flag.variants)),
        )
        self._conn.commit()

    def get(self, key: str) -> FeatureFlag:
        row = self._conn.execute("SELECT * FROM flags WHERE key = ?", (key,)).fetchone()
        if row is None:
            raise FlagNotFoundError(key)
        rules = [TargetingRule(**r) for r in json.loads(row["targeting_rules"])]
        return FeatureFlag(
            key=row["key"], enabled=bool(row["enabled"]), rollout_percentage=row["rollout_percentage"],
            targeting_rules=rules, variants=json.loads(row["variants"]),
        )

    def list_all(self) -> list[FeatureFlag]:
        rows = self._conn.execute("SELECT key FROM flags").fetchall()
        return [self.get(row["key"]) for row in rows]

    def delete(self, key: str) -> None:
        self._conn.execute("DELETE FROM flags WHERE key = ?", (key,))
        self._conn.commit()

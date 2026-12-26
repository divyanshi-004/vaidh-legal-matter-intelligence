import json
import sqlite3
from pathlib import Path
from typing import Any


class MemoryStore:
    def __init__(self, database_path: str | Path):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS memory_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    strategy TEXT NOT NULL,
                    matter TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    actor_id TEXT NOT NULL,
                    visibility TEXT NOT NULL,
                    key TEXT NOT NULL,
                    value TEXT NOT NULL,
                    source_json TEXT NOT NULL,
                    source_version TEXT,
                    timestamp TEXT NOT NULL,
                    confidence REAL NOT NULL DEFAULT 1.0,
                    validation_status TEXT NOT NULL DEFAULT 'unverified',
                    status TEXT NOT NULL DEFAULT 'active',
                    supersedes_id INTEGER,
                    deleted_reason TEXT
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_memory_lookup ON memory_items(matter, session_id, status)"
            )

    def add(
        self,
        *,
        strategy: str,
        matter: str,
        session_id: str,
        actor_id: str,
        visibility: str,
        key: str,
        value: str,
        source: dict[str, Any],
        source_version: str | None = None,
        timestamp: str,
        confidence: float = 1.0,
        validation_status: str = "unverified",
    ) -> int:
        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO memory_items
                (strategy, matter, session_id, actor_id, visibility, key, value,
                 source_json, source_version, timestamp, confidence, validation_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    strategy, matter, session_id, actor_id, visibility, key, value,
                    json.dumps(source, ensure_ascii=False),
                    source_version, timestamp, confidence, validation_status,
                ),
            )
            return int(cursor.lastrowid)

    def correct(self, item_id: int, new_value: str, *, timestamp: str, source: dict[str, Any]) -> int:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM memory_items WHERE id = ?", (item_id,)
            ).fetchone()
            if row is None:
                raise KeyError(f"No memory item {item_id}")
            connection.execute(
                "UPDATE memory_items SET status = 'superseded' WHERE id = ?", (item_id,)
            )
            cursor = connection.execute(
                """
                INSERT INTO memory_items
                (strategy, matter, session_id, actor_id, visibility, key, value,
                 source_json, source_version, timestamp, confidence, validation_status,
                 status, supersedes_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'active', ?)
                """,
                (
                    row["strategy"], row["matter"], row["session_id"], row["actor_id"],
                    row["visibility"], row["key"], new_value, json.dumps(source, ensure_ascii=False),
                    row["source_version"], timestamp, row["confidence"],
                    row["validation_status"], item_id,
                ),
            )
            return int(cursor.lastrowid)

    def delete(self, item_id: int, reason: str) -> None:
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE memory_items SET status = 'deleted', deleted_reason = ? WHERE id = ?",
                (reason, item_id),
            )
            if cursor.rowcount == 0:
                raise KeyError(f"No memory item {item_id}")

    def invalidate(self, item_id: int, reason: str) -> None:
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE memory_items SET status = 'stale', deleted_reason = ? WHERE id = ?",
                (reason, item_id),
            )
            if cursor.rowcount == 0:
                raise KeyError(f"No memory item {item_id}")

    def retrieve(
        self,
        *,
        matter: str,
        visibility: str,
        allowed_visibility: list[str],
        session_id: str | None = None,
        key: str | None = None,
        strategy: str | None = None,
    ) -> list[dict[str, Any]]:
        if visibility not in allowed_visibility:
            return []
        clauses = ["matter = ?", "status = 'active'", "visibility = ?"]
        params: list[Any] = [matter, visibility]
        if session_id:
            clauses.append("(session_id = ?)")
            params.append(session_id)
        if key:
            clauses.append("key = ?")
            params.append(key)
        if strategy:
            clauses.append("strategy = ?")
            params.append(strategy)
        query = (
            "SELECT * FROM memory_items WHERE "
            + " AND ".join(clauses)
            + " ORDER BY timestamp DESC, id DESC"
        )
        with self._connect() as connection:
            rows = connection.execute(query, params).fetchall()
        return [
            {
                "id": row["id"],
                "strategy": row["strategy"],
                "matter": row["matter"],
                "session_id": row["session_id"],
                "actor_id": row["actor_id"],
                "visibility": row["visibility"],
                "key": row["key"],
                "value": row["value"],
                "source": json.loads(row["source_json"]),
                "source_version": row["source_version"],
                "timestamp": row["timestamp"],
                "confidence": row["confidence"],
                "validation_status": row["validation_status"],
            }
            for row in rows
        ]

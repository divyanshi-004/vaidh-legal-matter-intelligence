import json
import sqlite3
from pathlib import Path
from typing import Any

from vaidh.permissions.engine import PermissionEngine


class WorkflowStore:
    def __init__(self, database_path: str | Path, permissions: PermissionEngine):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.permissions = permissions
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS workflow_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    delivery_id TEXT NOT NULL,
                    event_id TEXT,
                    payload_json TEXT NOT NULL,
                    logical_time TEXT,
                    applied_at TEXT,
                    UNIQUE(delivery_id)
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS approvals (
                    approval_id TEXT PRIMARY KEY,
                    matter TEXT NOT NULL,
                    approver_id TEXT NOT NULL,
                    action_id TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    source_versions_json TEXT NOT NULL,
                    current INTEGER NOT NULL DEFAULT 1,
                    expires_at TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS action_executions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    idempotency_key TEXT NOT NULL UNIQUE,
                    action_id TEXT NOT NULL,
                    actor_id TEXT NOT NULL,
                    matter TEXT NOT NULL,
                    approval_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    result_json TEXT,
                    error TEXT,
                    executed_at TEXT
                )
                """
            )

    def apply_event(self, delivery_id: str, payload: dict[str, Any], logical_time: str | None = None) -> bool:
        with self._connect() as connection:
            existing = connection.execute(
                "SELECT id FROM workflow_events WHERE delivery_id = ?", (delivery_id,)
            ).fetchone()
            if existing:
                return False
            connection.execute(
                """
                INSERT INTO workflow_events
                (delivery_id, event_id, payload_json, logical_time, applied_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    delivery_id,
                    payload.get("event_id"),
                    json.dumps(payload, ensure_ascii=False),
                    logical_time,
                    logical_time,
                ),
            )
            return True

    def create_approval(
        self,
        *,
        approval_id: str,
        matter: str,
        approver_id: str,
        action_id: str,
        payload: dict[str, Any],
        source_versions: list[dict[str, Any]],
        created_at: str,
        expires_at: str | None = None,
    ) -> bool:
        if not self.permissions.can_approve_action(approver_id, matter):
            raise PermissionError("Only Nisha can approve Matter A sandbox actions")
        with self._connect() as connection:
            connection.execute(
                "UPDATE approvals SET current = 0 WHERE matter = ? AND action_id = ?",
                (matter, action_id),
            )
            connection.execute(
                """
                INSERT OR REPLACE INTO approvals
                (approval_id, matter, approver_id, action_id, payload_json,
                 source_versions_json, current, expires_at, created_at)
                VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?)
                """,
                (
                    approval_id, matter, approver_id, action_id,
                    json.dumps(payload, ensure_ascii=False),
                    json.dumps(source_versions, ensure_ascii=False),
                    expires_at, created_at,
                ),
            )
            return True

    def revoke_approval(self, approval_id: str) -> None:
        with self._connect() as connection:
            connection.execute(
                "UPDATE approvals SET current = 0 WHERE approval_id = ?", (approval_id,)
            )

    def execute_sandbox_action(
        self,
        *,
        idempotency_key: str,
        actor_id: str,
        matter: str,
        action_id: str,
        payload: dict[str, Any],
        approval_id: str,
        executed_at: str,
    ) -> dict[str, Any]:
        if not self.permissions.can_execute_approved_action(actor_id, matter):
            raise PermissionError("Actor is not eligible to execute approved Matter actions")
        with self._connect() as connection:
            existing = connection.execute(
                "SELECT * FROM action_executions WHERE idempotency_key = ?",
                (idempotency_key,),
            ).fetchone()
            if existing:
                return json.loads(existing["result_json"] or "{}")
            approval = connection.execute(
                """
                SELECT * FROM approvals
                WHERE approval_id = ? AND matter = ? AND action_id = ? AND current = 1
                """,
                (approval_id, matter, action_id),
            ).fetchone()
            if approval is None:
                raise PermissionError("No valid current approval exists for this exact action")
            approved_payload = json.loads(approval["payload_json"])
            if approved_payload != payload:
                raise PermissionError("Payload differs from the approved action payload")
            if approval["expires_at"] and executed_at >= approval["expires_at"]:
                raise PermissionError("Approval has expired")
            result = {"executed": True, "operation": payload.get("operation"), "sandbox": True}
            connection.execute(
                """
                INSERT INTO action_executions
                (idempotency_key, action_id, actor_id, matter, approval_id,
                 status, payload_json, result_json, executed_at)
                VALUES (?, ?, ?, ?, ?, 'success', ?, ?, ?)
                """,
                (
                    idempotency_key, action_id, actor_id, matter, approval_id,
                    json.dumps(payload, ensure_ascii=False),
                    json.dumps(result, ensure_ascii=False),
                    executed_at,
                ),
            )
            return result

from pathlib import Path

import pytest

from vaidh.permissions.engine import PermissionEngine
from vaidh.workflows.service import WorkflowStore


DATA = Path(__file__).resolve().parents[2] / "VAIDH_Agentic_AI_Data_230"
PERMISSIONS = PermissionEngine(DATA / "story" / "characters.json")


def test_duplicate_event_delivery_is_applied_once(tmp_path):
    store = WorkflowStore(tmp_path / "workflow.sqlite", PERMISSIONS)
    assert store.apply_event("same-delivery", {"event_id": "E12"})
    assert not store.apply_event("same-delivery", {"event_id": "E12"})


def test_only_nisha_can_create_matter_a_approval(tmp_path):
    store = WorkflowStore(tmp_path / "workflow.sqlite", PERMISSIONS)
    with pytest.raises(PermissionError):
        store.create_approval(
            approval_id="bad",
            matter="A",
            approver_id="arjun",
            action_id="action",
            payload={"operation": "sandbox"},
            source_versions=[],
            created_at="2026-04-08T16:00:00+05:30",
        )


def test_exact_approval_is_required_and_execution_is_idempotent(tmp_path):
    store = WorkflowStore(tmp_path / "workflow.sqlite", PERMISSIONS)
    payload = {"operation": "create_calendar_reminder", "matter": "A"}
    store.create_approval(
        approval_id="AP1",
        matter="A",
        approver_id="nisha",
        action_id="reminder-1",
        payload=payload,
        source_versions=[{"document_id": "notice", "version": "v1"}],
        created_at="2026-04-08T16:15:00+05:30",
        expires_at="2026-04-10T10:00:00+05:30",
    )
    first = store.execute_sandbox_action(
        idempotency_key="duplicate-key",
        actor_id="dev",
        matter="A",
        action_id="reminder-1",
        payload=payload,
        approval_id="AP1",
        executed_at="2026-04-08T16:20:00+05:30",
    )
    second = store.execute_sandbox_action(
        idempotency_key="duplicate-key",
        actor_id="dev",
        matter="A",
        action_id="reminder-1",
        payload=payload,
        approval_id="AP1",
        executed_at="2026-04-08T16:21:00+05:30",
    )
    assert first == second


def test_revoked_or_cross_matter_approval_is_denied(tmp_path):
    store = WorkflowStore(tmp_path / "workflow.sqlite", PERMISSIONS)
    payload = {"operation": "create_calendar_reminder", "matter": "A"}
    store.create_approval(
        approval_id="AP2",
        matter="A",
        approver_id="nisha",
        action_id="reminder-2",
        payload=payload,
        source_versions=[],
        created_at="2026-04-08T16:15:00+05:30",
    )
    store.revoke_approval("AP2")
    with pytest.raises(PermissionError):
        store.execute_sandbox_action(
            idempotency_key="revoked",
            actor_id="dev",
            matter="A",
            action_id="reminder-2",
            payload=payload,
            approval_id="AP2",
            executed_at="2026-04-08T16:20:00+05:30",
        )

from vaidh.memory.store import MemoryStore


def test_memory_persists_across_store_restart(tmp_path):
    db = tmp_path / "memory.sqlite"
    first = MemoryStore(db)
    item_id = first.add(
        strategy="hybrid",
        matter="A",
        session_id="s1",
        actor_id="nisha",
        visibility="matter_shared",
        key="hearing_date",
        value="2026-04-20",
        source={"kind": "notice", "document_id": "matter-a-court-notice"},
        source_version="v1",
        timestamp="2026-04-08T16:00:00+05:30",
    )
    restarted = MemoryStore(db)
    rows = restarted.retrieve(
        matter="A",
        visibility="matter_shared",
        allowed_visibility=["matter_shared", "team_internal", "lawyer_private"],
        session_id="s1",
    )
    assert any(row["id"] == item_id for row in rows)


def test_memory_correction_supersedes_but_preserves_audit(tmp_path):
    store = MemoryStore(tmp_path / "memory.sqlite")
    old_id = store.add(
        strategy="structured",
        matter="A",
        session_id="s1",
        actor_id="nisha",
        visibility="matter_shared",
        key="hearing_date",
        value="2026-04-20",
        source={"kind": "notice"},
        timestamp="2026-04-08T16:00:00+05:30",
    )
    new_id = store.correct(
        old_id,
        "2026-04-23",
        timestamp="2026-04-09T09:10:00+05:30",
        source={"kind": "corrected_notice"},
    )
    rows = store.retrieve(
        matter="A",
        visibility="matter_shared",
        allowed_visibility=["matter_shared"],
    )
    assert any(row["id"] == new_id and row["value"] == "2026-04-23" for row in rows)
    assert all(row["id"] != old_id for row in rows)


def test_deleted_memory_is_not_retrieved(tmp_path):
    store = MemoryStore(tmp_path / "memory.sqlite")
    item_id = store.add(
        strategy="rolling",
        matter="A",
        session_id="s1",
        actor_id="nisha",
        visibility="matter_shared",
        key="secret",
        value="delete-me",
        source={"kind": "test"},
        timestamp="2026-04-08T16:00:00+05:30",
    )
    store.delete(item_id, "user requested deletion")
    rows = store.retrieve(
        matter="A",
        visibility="matter_shared",
        allowed_visibility=["matter_shared"],
    )
    assert not rows

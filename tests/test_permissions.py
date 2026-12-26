from pathlib import Path

import pytest

from vaidh.core.exceptions import PermissionDeniedError
from vaidh.permissions.engine import PermissionEngine


DATA = Path(__file__).resolve().parents[2] / "VAIDH_Agentic_AI_Data_230"
ENGINE = PermissionEngine(DATA / "story" / "characters.json")


@pytest.mark.parametrize(
    ("actor", "visibility", "allowed"),
    [
        ("nisha", "matter_shared", True),
        ("nisha", "team_internal", True),
        ("nisha", "lawyer_private", True),
        ("arjun", "matter_shared", True),
        ("arjun", "team_internal", True),
        ("arjun", "lawyer_private", False),
        ("meera", "matter_shared", True),
        ("meera", "team_internal", False),
        ("meera", "lawyer_private", False),
        ("kavya", "lawyer_private", True),
        ("dev", "lawyer_private", False),
    ],
)
def test_matter_a_visibility(actor, visibility, allowed):
    assert ENGINE.can_read(actor, "A", visibility) is allowed


def test_farah_cannot_access_matter_a():
    assert not ENGINE.can_read("farah", "A", "matter_shared")
    assert ENGINE.can_read("farah", "B", "lawyer_private")


@pytest.mark.parametrize("actor", ["nisha", "arjun", "meera", "kavya", "dev", "farah"])
def test_all_recognized_actors_access_public_research(actor):
    assert ENGINE.can_access_public_research(actor)


def test_only_nisha_approves_matter_a():
    assert ENGINE.can_approve_action("nisha", "A")
    for actor in ("arjun", "meera", "kavya", "dev", "farah"):
        assert not ENGINE.can_approve_action(actor, "A")


@pytest.mark.parametrize(
    ("actor", "eligible"),
    [
        ("nisha", True),
        ("arjun", True),
        ("kavya", True),
        ("dev", True),
        ("meera", False),
        ("farah", False),
    ],
)
def test_execution_eligibility(actor, eligible):
    assert ENGINE.can_execute_approved_action(actor, "A") is eligible


def test_unapproved_action_cannot_execute():
    with pytest.raises(PermissionDeniedError):
        ENGINE.require_approved_execution("nisha", "A", approved_action=False)

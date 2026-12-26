import json
from pathlib import Path
from typing import Any

from vaidh.core.exceptions import DataNotFoundError, PermissionDeniedError


class PermissionEngine:
    def __init__(self, characters_path: str | Path):
        self.characters_path = Path(characters_path)
        if not self.characters_path.is_file():
            raise DataNotFoundError(f"Trusted actor file missing: {self.characters_path}")
        payload = json.loads(self.characters_path.read_text(encoding="utf-8"))
        self.public_research = bool(payload.get("public_research"))
        self.characters = {
            actor["actor_id"]: actor
            for actor in payload.get("characters", [])
            if isinstance(actor, dict) and actor.get("actor_id")
        }

    def get_actor(self, actor_id: str) -> dict[str, Any]:
        actor = self.characters.get(actor_id)
        if actor is None:
            raise DataNotFoundError(f"Unknown trusted actor_id={actor_id!r}")
        return actor

    def can_access_matter(self, actor_id: str, matter_id: str) -> bool:
        actor = self.get_actor(actor_id)
        return matter_id in actor.get("allowed_matters", [])

    def can_read(self, actor_id: str, matter_id: str, visibility: str) -> bool:
        actor = self.get_actor(actor_id)
        return (
            matter_id in actor.get("allowed_matters", [])
            and visibility in actor.get("allowed_visibility", [])
        )

    def can_access_public_research(self, actor_id: str) -> bool:
        self.get_actor(actor_id)
        return self.public_research

    def can_approve_action(self, actor_id: str, matter_id: str) -> bool:
        actor = self.get_actor(actor_id)
        return (
            matter_id in actor.get("allowed_matters", [])
            and actor_id == "nisha"
            and actor.get("may_approve_story_sandbox_actions") is True
        )

    def can_execute_approved_action(self, actor_id: str, matter_id: str) -> bool:
        actor = self.get_actor(actor_id)
        execution_capable = actor.get("may_execute_approved_story_actions") is True
        approved = self.can_approve_action(actor_id, matter_id)
        return execution_capable and (approved or actor_id in {"arjun", "kavya", "dev"})

    def require_approved_execution(
        self,
        actor_id: str,
        matter_id: str,
        approved_action: bool,
    ) -> None:
        if not approved_action:
            raise PermissionDeniedError(
                f"No currently approved action exists for matter {matter_id!r}"
            )
        if not self.can_execute_approved_action(actor_id, matter_id):
            raise PermissionDeniedError(
                f"Actor {actor_id!r} is not eligible to execute approved matter {matter_id!r} actions"
            )

    def require_read(self, actor_id: str, matter_id: str, visibility: str) -> None:
        if not self.can_read(actor_id, matter_id, visibility):
            raise PermissionDeniedError(
                f"Actor {actor_id!r} cannot read visibility {visibility!r} for matter {matter_id!r}"
            )

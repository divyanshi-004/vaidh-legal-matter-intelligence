from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class TaskStep:
    task_id: str
    capability: str
    input: dict[str, Any] = field(default_factory=dict)
    dependencies: list[str] = field(default_factory=list)
    status: str = "pending"
    result: Any = None
    error: str | None = None
    attempts: int = 0
    latency_ms: float = 0.0


@dataclass
class ExecutionTrace:
    approach: str
    steps: list[dict[str, Any]] = field(default_factory=list)
    token_usage: dict[str, int] = field(default_factory=dict)
    total_latency_ms: float = 0.0
    replans: int = 0
    stopped: bool = False
    clarification: str | None = None

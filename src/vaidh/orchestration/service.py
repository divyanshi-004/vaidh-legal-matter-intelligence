from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
import time
from typing import Any, Callable

from vaidh.core.models import ExecutionTrace, TaskStep


class CapabilityRegistry:
    def __init__(self):
        self._capabilities: dict[str, Callable] = {}

    def register(self, name: str, handler: Callable) -> None:
        self._capabilities[name] = handler

    def has(self, name: str) -> bool:
        return name in self._capabilities

    def execute(self, step: TaskStep) -> Any:
        if step.capability not in self._capabilities:
            raise LookupError(f"No capability registered for {step.capability}")
        return self._capabilities[step.capability](step.input)


class Orchestrator:
    APPROACHES = {"single", "sequential", "parallel", "adaptive"}

    def __init__(self, registry: CapabilityRegistry, max_attempts: int = 2):
        self.registry = registry
        self.max_attempts = max_attempts

    def classify(self, request: str) -> str:
        lowered = request.lower()
        if any(word in lowered for word in ("approve", "execute", "reminder")):
            return "workflow"
        if any(word in lowered for word in ("cite", "citation", "judgment", "authority", "research")):
            return "investigation"
        if any(word in lowered for word in ("remember", "memory", "correct", "recall")):
            return "memory"
        return "general"

    def build_plan(self, request: str) -> list[TaskStep]:
        kind = self.classify(request)
        if kind == "investigation":
            return [
                TaskStep("classify", "classification", {"request": request}),
                TaskStep("retrieve_plain", "retrieval_plain", {"query": request}, ["classify"]),
                TaskStep("retrieve_metadata", "retrieval_metadata", {"query": request}, ["classify"]),
                TaskStep("rank_evidence", "rank_evidence", {}, ["retrieve_plain", "retrieve_metadata"]),
            ]
        if kind == "workflow":
            return [
                TaskStep("inspect_request", "classification", {"request": request}),
                TaskStep("check_permissions", "permissions", {}, ["inspect_request"]),
                TaskStep("prepare_proposal", "proposal", {}, ["check_permissions"]),
            ]
        return [TaskStep("classify", "classification", {"request": request})]

    def _execute_step(self, step: TaskStep, trace: ExecutionTrace) -> None:
        step.status = "running"
        started = time.perf_counter()
        while step.attempts < self.max_attempts:
            step.attempts += 1
            try:
                step.result = self.registry.execute(step)
                step.status = "completed"
                break
            except Exception as exc:
                step.error = f"{type(exc).__name__}: {exc}"
        step.latency_ms = (time.perf_counter() - started) * 1000
        trace.total_latency_ms += step.latency_ms
        trace.steps.append(asdict(step))
        if step.status != "completed":
            trace.replans += 1
            if step.attempts >= self.max_attempts:
                step.status = "failed"

    def execute(self, request: str, approach: str = "adaptive") -> ExecutionTrace:
        if approach not in self.APPROACHES:
            raise ValueError(f"Unknown orchestration approach: {approach}")
        plan = self.build_plan(request)
        trace = ExecutionTrace(approach=approach)
        by_id = {step.task_id: step for step in plan}

        if approach == "single":
            if plan:
                combined = TaskStep("single_task", "classification", {"request": request})
                combined.result = (
                    self.registry.execute(combined)
                    if self.registry.has("classification")
                    else {"classification": self.classify(request)}
                )
                trace.steps.append(asdict(combined))
                return trace

        pending = set(by_id)
        completed: set[str] = set()
        while pending:
            ready = [
                by_id[task_id]
                for task_id in pending
                if set(by_id[task_id].dependencies) <= completed
            ]
            if not ready:
                trace.stopped = True
                trace.clarification = "Dependency cycle or missing prerequisite"
                break
            if approach == "parallel":
                with ThreadPoolExecutor(max_workers=max(1, len(ready))) as pool:
                    futures = {
                        pool.submit(self._execute_step, step, trace): step
                        for step in ready
                    }
                    for future in as_completed(futures):
                        future.result()
            else:
                for step in ready:
                    self._execute_step(step, trace)
            for step in ready:
                pending.remove(step.task_id)
                if step.status == "completed":
                    completed.add(step.task_id)
                else:
                    if approach == "adaptive":
                        trace.replans += 1
                        return trace
                    trace.stopped = True
        return trace

    def execute_validated_plan(
        self,
        plan: list[TaskStep],
        approach: str = "adaptive",
    ) -> ExecutionTrace:
        if approach not in self.APPROACHES:
            raise ValueError(f"Unknown orchestration approach: {approach}")
        if len(plan) > 8:
            raise ValueError("Model plan exceeds the maximum of 8 tasks")
        task_ids = {step.task_id for step in plan}
        if len(task_ids) != len(plan):
            raise ValueError("Model plan contains duplicate task IDs")
        allowed = {
            "classification",
            "permissions",
            "proposal",
            "retrieval_plain",
            "retrieval_metadata",
            "rank_evidence",
            "search_judgments",
            "retrieve_passages",
            "retrieve_metadata",
            "compare_evidence",
            "validate_citations",
        }
        for step in plan:
            if step.capability not in allowed:
                raise ValueError(
                    f"Model requested disallowed capability: {step.capability}"
                )
            if any(dependency not in task_ids for dependency in step.dependencies):
                raise ValueError(
                    f"Task {step.task_id} has an unknown dependency"
                )

        trace = ExecutionTrace(approach=approach)
        by_id = {step.task_id: step for step in plan}
        pending = set(by_id)
        completed: set[str] = set()
        while pending:
            ready = [
                by_id[task_id]
                for task_id in pending
                if set(by_id[task_id].dependencies) <= completed
            ]
            if not ready:
                trace.stopped = True
                trace.clarification = "Dependency cycle or missing prerequisite"
                break
            for step in ready:
                self._execute_step(step, trace)
            for step in ready:
                pending.remove(step.task_id)
                if step.status == "completed":
                    completed.add(step.task_id)
                else:
                    trace.replans += 1
                    return trace
        return trace

from vaidh.core.models import TaskStep
from vaidh.orchestration.service import CapabilityRegistry, Orchestrator


def test_dependency_plan_respects_order():
    registry = CapabilityRegistry()
    registry.register("classification", lambda payload: "classified")
    registry.register("retrieval_plain", lambda payload: "plain")
    registry.register("retrieval_metadata", lambda payload: "metadata")
    registry.register("rank_evidence", lambda payload: "ranked")
    trace = Orchestrator(registry).execute(
        "Investigate the judgment authority",
        "sequential",
    )
    task_ids = [step["task_id"] for step in trace.steps]
    assert task_ids.index("retrieve_plain") < task_ids.index("rank_evidence")
    assert task_ids.index("retrieve_metadata") < task_ids.index("rank_evidence")


def test_parallel_approach_handles_independent_tasks():
    registry = CapabilityRegistry()
    registry.register("classification", lambda payload: "classified")
    registry.register("retrieval_plain", lambda payload: "plain")
    registry.register("retrieval_metadata", lambda payload: "metadata")
    registry.register("rank_evidence", lambda payload: "ranked")
    trace = Orchestrator(registry).execute(
        "Find citation authorities",
        "parallel",
    )
    assert trace.steps
    assert not trace.stopped


def test_tool_failure_replans_in_adaptive_approach():
    registry = CapabilityRegistry()
    registry.register("classification", lambda payload: (_ for _ in ()).throw(RuntimeError("failed")))
    trace = Orchestrator(registry, max_attempts=2).execute("Investigate", "adaptive")
    assert trace.replans >= 1


def test_model_plan_rejects_disallowed_tool():
    registry = CapabilityRegistry()
    plan = [
        TaskStep("unsafe", "arbitrary_python", {"code": "print('unsafe')"}),
    ]
    try:
        Orchestrator(registry).execute_validated_plan(plan)
        assert False, "disallowed model tool should be rejected"
    except ValueError as exc:
        assert "disallowed capability" in str(exc)

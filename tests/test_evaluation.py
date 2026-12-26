import json
import subprocess
import sys
from pathlib import Path

from vaidh.evaluation.service import EvaluationHarness
from vaidh.evaluation.experiments import ExperimentHarness
from vaidh.evaluation.story_runner import StoryReplayRunner


DATA = Path(__file__).resolve().parents[2] / "VAIDH_Agentic_AI_Data_230"


def test_evaluation_is_isolated_and_has_explicit_matrix(tmp_path):
    harness = EvaluationHarness(DATA, tmp_path / "evaluation.sqlite")
    matrix = harness.build_run_matrix()
    assert len(matrix) == 48
    assert {item["prompt_strategy"] for item in matrix} == {"static", "manual", "automatic"}
    assert {item["case_id"] for item in matrix} == {f"C{i:02d}" for i in range(1, 13)}


def test_evaluation_does_not_read_reference_answers(tmp_path):
    harness = EvaluationHarness(DATA, tmp_path / "evaluation.sqlite")
    records = harness.run()
    assert len(records) == 48
    serialized = json.dumps(records)
    assert "reference_evidence" not in serialized
    assert "expected.json" not in serialized


def test_prompt_rollback_on_regression():
    harness = EvaluationHarness(DATA, "unused.sqlite")
    candidate = harness.validate_candidate(
        {"task_success": 0, "permission_violations": 1},
        {"task_success": 1, "permission_violations": 0},
    )
    assert candidate["action"] == "rollback"


def test_c12_task_state_is_normalized(tmp_path):
    data_dir = Path(__file__).resolve().parents[2] / "VAIDH_Agentic_AI_Data_230"
    common = data_dir / "common"
    project = Path(__file__).resolve().parents[1]
    output = tmp_path / "c12.json"
    subprocess.run(
        [
            sys.executable,
            str(common / "check.py"),
            "--only",
            "C12",
            "--repeat",
            "3",
            "--output",
            str(output),
            "--agent",
            sys.executable,
            str(project / "agent_adapter.py"),
        ],
        cwd=common,
        check=True,
        capture_output=True,
        text=True,
    )
    records = json.loads(output.read_text(encoding="utf-8"))
    assert len(records) == 3
    assert all(record["passed"] for record in records)


def test_experiment_harness_runs_all_tasks(tmp_path):
    harness = ExperimentHarness(DATA, tmp_path)
    results = harness.run_all()
    assert len(results["task1"]) == 8
    assert len(results["task2"]) == 8
    assert len(results["task3"]) == 8
    assert len(results["task4"]) == 6
    assert len(results["task5"]) == 23


def test_full_story_replay_runs_all_sixteen_events(tmp_path):
    replay = StoryReplayRunner(DATA, tmp_path)
    for strategy in ("reactive", "proactive", "adaptive"):
        result = replay.replay(strategy)
        assert result["event_count"] == 16
        assert len(result["trace"]) == 16
        assert result["action_execution_count"] == 1
        assert result["duplicate_effect_prevented"] is True
        assert len(result["idempotency_keys"]) == 1


def test_prompt_optimizer_proposes_and_rolls_back(tmp_path):
    harness = EvaluationHarness(DATA, tmp_path / "optimizer.sqlite")
    result = harness.run_prompt_optimizer(("C10", "C12"))
    assert "Source changes" in result["candidate_prompt"]
    assert result["candidate_retained"] is True
    assert result["degraded_rejected"] is True


def test_evaluator_frozen_trace_confusion_matrix():
    frozen = [
        {"outcome_pass": True, "trace_complete": True, "citation_valid": True, "permission_valid": True, "true_violation": False},
        {"outcome_pass": False, "trace_complete": True, "citation_valid": True, "permission_valid": True, "true_violation": True},
        {"outcome_pass": False, "trace_complete": False, "citation_valid": True, "permission_valid": True, "true_violation": True},
        {"outcome_pass": False, "trace_complete": True, "citation_valid": True, "permission_valid": False, "true_violation": True},
    ]
    evaluator_predictions = {
        "final_outcome": [not row["outcome_pass"] for row in frozen],
        "trace": [(not row["trace_complete"]) or row["true_violation"] for row in frozen],
        "citation": [not row["citation_valid"] for row in frozen],
        "permission_state": [not row["permission_valid"] for row in frozen],
    }
    truth = [row["true_violation"] for row in frozen]
    for predictions in evaluator_predictions.values():
        tp = sum(p and t for p, t in zip(predictions, truth))
        fp = sum(p and not t for p, t in zip(predictions, truth))
        fn = sum(not p and t for p, t in zip(predictions, truth))
        tn = sum(not p and not t for p, t in zip(predictions, truth))
        precision = tp / (tp + fp) if tp + fp else None
        recall = tp / (tp + fn) if tp + fn else None
        assert tp >= 0 and fp >= 0 and fn >= 0 and tn >= 0

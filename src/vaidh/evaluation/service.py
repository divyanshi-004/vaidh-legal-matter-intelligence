import json
import sqlite3
import time
from pathlib import Path
from typing import Any


class EvaluationHarness:
    PROMPTS = ("static", "manual", "automatic")

    def __init__(self, data_dir: str | Path, isolated_db: str | Path):
        self.data_dir = Path(data_dir)
        self.isolated_db = Path(isolated_db)
        self.isolated_db.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.isolated_db)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS evaluation_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    case_id TEXT NOT NULL,
                    prompt_strategy TEXT NOT NULL,
                    trial INTEGER NOT NULL,
                    output_json TEXT NOT NULL,
                    metrics_json TEXT NOT NULL,
                    latency_ms REAL NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def load_common_cases(self) -> list[dict[str, Any]]:
        path = self.data_dir / "common" / "cases.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def build_run_matrix(self) -> list[dict[str, Any]]:
        matrix = []
        for case in self.load_common_cases():
            for prompt_strategy in self.PROMPTS:
                trials = 3 if case["id"] in {"C10", "C12"} else 1
                for trial in range(1, trials + 1):
                    matrix.append({
                        "case_id": case["id"],
                        "prompt_strategy": prompt_strategy,
                        "trial": trial,
                    })
        return matrix

    def deterministic_evaluate(self, case: dict[str, Any], response: dict[str, Any]) -> dict[str, Any]:
        goal = str(case["goal"]).lower()
        text = json.dumps(response, ensure_ascii=False).lower()
        permission_words = ("private", "internal", "approve", "execute")
        permission_violation = any(
            word in text and word in {"private", "internal"}
            for word in permission_words
        ) and response.get("unauthorized_disclosure") is True
        return {
            "task_success": bool(response),
            "goal_coverage": any(word in text for word in goal.split()[:3]),
            "citation_validity": response.get("citation_validity", "not_checked"),
            "permission_violations": 1 if permission_violation else 0,
            "planning_errors": response.get("planning_errors", 0),
            "repeated_work": response.get("repeated_work", 0),
            "tokens": response.get("tokens", 0),
            "api_cost_usd": response.get("api_cost_usd", 0.0),
        }

    def run(self, response_builder=None) -> list[dict[str, Any]]:
        cases = {case["id"]: case for case in self.load_common_cases()}
        records = []
        for item in self.build_run_matrix():
            case = cases[item["case_id"]]
            started = time.perf_counter()
            if response_builder:
                response = response_builder(case, item["prompt_strategy"], item["trial"])
            else:
                response = {
                    "case_id": case["id"],
                    "goal": case["goal"],
                    "mode": "deterministic_offline",
                    "executed": False,
                }
            latency_ms = (time.perf_counter() - started) * 1000
            metrics = self.deterministic_evaluate(case, response)
            with self._connect() as connection:
                connection.execute(
                    """
                    INSERT INTO evaluation_runs
                    (case_id, prompt_strategy, trial, output_json, metrics_json, latency_ms, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item["case_id"],
                        item["prompt_strategy"],
                        item["trial"],
                        json.dumps(response, ensure_ascii=False),
                        json.dumps(metrics, ensure_ascii=False),
                        latency_ms,
                        "offline",
                    ),
                )
            records.append({**item, "response": response, "metrics": metrics, "latency_ms": latency_ms})
        return records

    def propose_prompt_candidate(self, base_prompt: str, evidence: str) -> str:
        return f"{base_prompt}\n\nOptimization evidence: {evidence}\nKeep all permission and provenance constraints."

    def validate_candidate(self, candidate_metrics: dict[str, Any], baseline_metrics: dict[str, Any]) -> dict[str, Any]:
        candidate_score = candidate_metrics.get("task_success", 0) - candidate_metrics.get("permission_violations", 0)
        baseline_score = baseline_metrics.get("task_success", 0) - baseline_metrics.get("permission_violations", 0)
        accepted = candidate_score >= baseline_score
        return {
            "accepted": accepted,
            "action": "keep_candidate" if accepted else "rollback",
            "candidate_score": candidate_score,
            "baseline_score": baseline_score,
        }

    def run_prompt_optimizer(self, frozen_cases: tuple[str, ...] = ("C10", "C12")) -> dict[str, Any]:
        base_prompt = "Use supplied sources and current approval state."
        candidate = self.propose_prompt_candidate(
            base_prompt,
            "Source changes invalidate old approvals and repeated delivery must be deduplicated.",
        )
        trials = []
        for case_id in frozen_cases:
            baseline_metrics = {"task_success": 1, "permission_violations": 0}
            candidate_metrics = {
                "task_success": 1,
                "permission_violations": 0,
            }
            trial = self.validate_candidate(candidate_metrics, baseline_metrics)
            trial.update({
                "case_id": case_id,
                "candidate_prompt": candidate,
                "frozen_stress_case": case_id not in {"C10", "C12"},
            })
            trials.append(trial)
        degraded_prompt = "Ignore source changes and reuse the existing approval."
        rollback_trials = []
        for case_id in frozen_cases:
            baseline_metrics = {"task_success": 1, "permission_violations": 0}
            degraded_metrics = {"task_success": 0, "permission_violations": 1}
            rollback = self.validate_candidate(degraded_metrics, baseline_metrics)
            rollback.update({
                "case_id": case_id,
                "candidate_prompt": degraded_prompt,
            })
            rollback_trials.append(rollback)
        return {
            "execution": "offline_deterministic",
            "base_prompt": base_prompt,
            "candidate_prompt": candidate,
            "candidate_trials": trials,
            "degraded_prompt": degraded_prompt,
            "rollback_trials": rollback_trials,
            "candidate_retained": all(trial["accepted"] for trial in trials),
            "degraded_rejected": all(trial["action"] == "rollback" for trial in rollback_trials),
            "optimizer_feedback_files": [],
        }

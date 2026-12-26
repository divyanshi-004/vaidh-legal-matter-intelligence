import argparse
import json
from pathlib import Path

from vaidh.evaluation.experiments import ExperimentHarness
from vaidh.evaluation.story_runner import StoryReplayRunner


def main() -> None:
    parser = argparse.ArgumentParser(description="VAIDH Task 1-5 offline experiment harness")
    parser.add_argument("--data", default="../VAIDH_Agentic_AI_Data_230")
    parser.add_argument("--output", default="../VAIDH_Agentic_AI_Assignment/results")
    parser.add_argument("--skip-live-model-configs", action="store_true")
    parser.add_argument("--skip-story-replay", action="store_true")
    args = parser.parse_args()

    project = Path(__file__).resolve().parent
    data_dir = (project / args.data).resolve()
    output_dir = (project / args.output).resolve()
    harness = ExperimentHarness(data_dir, output_dir)
    results = harness.run_all()
    model_configs = []
    if not args.skip_live_model_configs:
        model_configs = harness.task2_live_model_configs()
        results["task2_model_configs"] = model_configs
    elif (output_dir / "experiment_summary.json").exists():
        prior = json.loads((output_dir / "experiment_summary.json").read_text(encoding="utf-8"))
        if "task2_model_configs" in prior:
            model_configs = prior["task2_model_configs"]
    results["task2_model_configs"] = model_configs
    replay_results = []
    if not args.skip_story_replay:
        replay = StoryReplayRunner(data_dir, output_dir)
        replay_results = [replay.replay(strategy) for strategy in ("reactive", "proactive", "adaptive")]
        replay_summary = {
            "execution": "offline_deterministic",
            "strategies": replay_results,
        }
        replay_path = output_dir / "task4_full_replay_summary.json"
        replay_path.write_text(json.dumps(replay_summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    summary_path = output_dir / "experiment_summary.json"
    output_dir.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "task1_runs": len(results["task1"]),
        "task2_runs": len(results["task2"]),
        "task2_model_config_runs": len(results["task2_model_configs"]),
        "task3_runs": len(results["task3"]),
        "task4_runs": len(results["task4"]),
        "task5_runs": len(results["task5"]),
        "task4_full_replay_runs": len(replay_results),
        "summary": str(summary_path),
        "execution": "offline_deterministic",
    }))


if __name__ == "__main__":
    main()

import argparse
import json
from pathlib import Path

from vaidh.evaluation.service import EvaluationHarness
from vaidh.config.settings import Settings
from vaidh.research import LegalResearchService


def main() -> None:
    parser = argparse.ArgumentParser(description="VAIDH isolated benchmark adapter")
    parser.add_argument("--data", default="../VAIDH_Agentic_AI_Data_230")
    parser.add_argument("--db", default="../runtime/benchmark.sqlite")
    parser.add_argument("--output", default="../runtime/benchmark_results.json")
    parser.add_argument("--research-question", default=None)
    parser.add_argument("--actor", default="kavya")
    parser.add_argument("--matter", default="A")
    parser.add_argument("--profile", choices=["plain", "metadata"], default="plain")
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    project = Path(__file__).resolve().parent
    data_dir = (project / args.data).resolve()
    db_path = (project / args.db).resolve()
    output_path = (project / args.output).resolve()
    if args.research_question:
        settings = Settings.from_env(project)
        service = LegalResearchService(settings)
        result = service.run(
            actor_id=args.actor,
            matter=args.matter,
            question=args.research_question,
            profile_name=args.profile,
            top_k=args.top_k,
        )
        print(json.dumps({
            "execution": result.execution,
            "plan": result.plan,
            "tool_trace": result.tool_trace,
            "brief": result.brief,
        }, indent=2, ensure_ascii=False))
        return
    harness = EvaluationHarness(data_dir, db_path)
    records = harness.run()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "runs": len(records),
        "output": str(output_path),
        "evaluation_only_files_accessed": 0,
    }))


if __name__ == "__main__":
    main()

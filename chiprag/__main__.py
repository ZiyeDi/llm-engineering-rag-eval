from __future__ import annotations

import argparse
import json
from pathlib import Path

from .agent import EngineeringRagAgent
from .evaluation import run_eval, write_markdown_report


def main() -> None:
    parser = argparse.ArgumentParser(description="AI chip engineering RAG copilot")
    sub = parser.add_subparsers(dest="command", required=True)

    answer_parser = sub.add_parser("answer", help="Answer an engineering question with citations")
    answer_parser.add_argument("question")
    answer_parser.add_argument("--corpus", default="corpus")
    answer_parser.add_argument("--trace", default="")

    eval_parser = sub.add_parser("evaluate", help="Run retrieval and citation evaluation")
    eval_parser.add_argument("--corpus", default="corpus")
    eval_parser.add_argument("--cases", default="eval/questions.jsonl")
    eval_parser.add_argument("--report", default="eval/report.md")

    args = parser.parse_args()
    if args.command == "answer":
        agent = EngineeringRagAgent(Path(args.corpus))
        trace = agent.answer(args.question)
        print(trace.answer)
        if args.trace:
            Path(args.trace).write_text(json.dumps(trace.to_dict(), indent=2), encoding="utf-8")
    elif args.command == "evaluate":
        results = run_eval(Path(args.corpus), Path(args.cases))
        write_markdown_report(results, Path(args.report))
        passed = sum(1 for result in results if result.passed)
        print(f"passed={passed}/{len(results)} report={args.report}")


if __name__ == "__main__":
    main()


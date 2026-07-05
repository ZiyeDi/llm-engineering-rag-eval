from __future__ import annotations

import argparse
from pathlib import Path

from .client import DEFAULT_BASE_URL, DEFAULT_MODEL, NvidiaNIMClient
from .evaluator import evaluate_response, load_cases, write_report
from .feature import triage_log
from .fixtures import FIXTURE_OUTPUTS


def main() -> None:
    parser = argparse.ArgumentParser(description="Debug NVIDIA Nemotron LLM tool-contract drift")
    sub = parser.add_subparsers(dest="command", required=True)

    fixture_parser = sub.add_parser("fixture-eval", help="Run reproducible v0/v1 debug fixtures")
    fixture_parser.add_argument("--cases", default="eval/cases.jsonl")
    fixture_parser.add_argument("--report", default="eval/report.md")

    live_parser = sub.add_parser("live-eval", help="Run cases against NVIDIA NIM")
    live_parser.add_argument("--cases", default="eval/cases.jsonl")
    live_parser.add_argument("--report", default="eval/live-report.md")
    live_parser.add_argument("--prompt-version", default="v1", choices=("v0", "v1"))
    live_parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    live_parser.add_argument("--model", default=DEFAULT_MODEL)

    triage_parser = sub.add_parser("triage", help="Triage a single log with NVIDIA NIM")
    triage_parser.add_argument("--log-file", required=True)
    triage_parser.add_argument("--prompt-version", default="v1", choices=("v0", "v1"))
    triage_parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    triage_parser.add_argument("--model", default=DEFAULT_MODEL)

    args = parser.parse_args()
    if args.command == "fixture-eval":
        cases = load_cases(Path(args.cases))
        results = []
        for prompt_version in ("v0", "v1"):
            for case in cases:
                response = FIXTURE_OUTPUTS[prompt_version][case.case_id]
                results.append(evaluate_response(case, prompt_version, response))
        write_report(results, Path(args.report))
        passed = sum(1 for result in results if result.passed)
        print(f"passed={passed}/{len(results)} report={args.report}")
    elif args.command == "live-eval":
        client = NvidiaNIMClient(base_url=args.base_url, model=args.model)
        cases = load_cases(Path(args.cases))
        results = []
        for case in cases:
            response = triage_log(client, case.log, prompt_version=args.prompt_version)
            results.append(evaluate_response(case, args.prompt_version, response))
        write_report(results, Path(args.report))
        passed = sum(1 for result in results if result.passed)
        print(f"passed={passed}/{len(results)} report={args.report}")
    elif args.command == "triage":
        log_text = Path(args.log_file).read_text(encoding="utf-8")
        client = NvidiaNIMClient(base_url=args.base_url, model=args.model)
        print(triage_log(client, log_text, prompt_version=args.prompt_version))


if __name__ == "__main__":
    main()

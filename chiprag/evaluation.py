from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path

from .agent import EngineeringRagAgent


@dataclass(frozen=True)
class EvalResult:
    question: str
    passed: bool
    expected_sources: tuple[str, ...]
    citations: tuple[str, ...]
    required_terms: tuple[str, ...]
    missing_terms: tuple[str, ...]
    warnings: tuple[str, ...]


def run_eval(corpus_dir: Path, eval_path: Path) -> list[EvalResult]:
    agent = EngineeringRagAgent(corpus_dir)
    results: list[EvalResult] = []
    for row in _read_jsonl(eval_path):
        trace = agent.answer(row["question"], k=4)
        answer_lower = trace.answer.lower()
        citations = trace.citations
        expected_sources = tuple(row.get("expected_sources", ()))
        required_terms = tuple(row.get("required_terms", ()))
        missing_terms = tuple(term for term in required_terms if term.lower() not in answer_lower)
        cited_sources = {citation.split("#")[0] for citation in citations}
        source_ok = all(source in cited_sources for source in expected_sources)
        passed = source_ok and not missing_terms and bool(citations)
        results.append(
            EvalResult(
                question=row["question"],
                passed=passed,
                expected_sources=expected_sources,
                citations=citations,
                required_terms=required_terms,
                missing_terms=missing_terms,
                warnings=trace.warnings,
            )
        )
    return results


def write_markdown_report(results: list[EvalResult], out_path: Path) -> None:
    passed = sum(1 for result in results if result.passed)
    lines = [
        "# RAG Evaluation Report",
        "",
        f"- Cases: {len(results)}",
        f"- Passed: {passed}",
        f"- Pass rate: {passed / max(len(results), 1):.0%}",
        "",
        "| Case | Result | Expected sources | Citations | Missing terms | Warnings |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for result in results:
        lines.append(
            "| "
            + " | ".join(
                [
                    result.question.replace("|", "\\|"),
                    "PASS" if result.passed else "FAIL",
                    ", ".join(result.expected_sources),
                    ", ".join(result.citations),
                    ", ".join(result.missing_terms) or "-",
                    ", ".join(result.warnings) or "-",
                ]
            )
            + " |"
        )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _read_jsonl(path: Path) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any


ALLOWED_CATEGORIES = {
    "auth_error",
    "dependency_error",
    "runtime_error",
    "tool_call_schema_error",
    "unknown",
}
ALLOWED_SEVERITIES = {"low", "medium", "high", "critical"}
REQUIRED_KEYS = {"category", "severity", "root_cause", "fix", "evidence", "confidence"}


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    log: str
    expected_category: str
    required_evidence: tuple[str, ...]


@dataclass(frozen=True)
class EvalResult:
    case_id: str
    prompt_version: str
    passed: bool
    schema_ok: bool
    expected_category: str
    actual_category: str
    missing_evidence: tuple[str, ...]
    error: str


class SchemaError(ValueError):
    pass


def load_cases(path: Path) -> list[EvalCase]:
    cases: list[EvalCase] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        cases.append(
            EvalCase(
                case_id=row["case_id"],
                log=row["log"],
                expected_category=row["expected_category"],
                required_evidence=tuple(row.get("required_evidence", ())),
            )
        )
    return cases


def parse_triage_response(text: str) -> dict[str, Any]:
    stripped = text.strip()
    if not stripped.startswith("{"):
        raise SchemaError("response must start with a JSON object, not prose or Markdown")
    if not stripped.endswith("}"):
        raise SchemaError("response must end with a JSON object")
    try:
        data = json.loads(stripped)
    except json.JSONDecodeError as exc:
        raise SchemaError(f"invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise SchemaError("response JSON must be an object")

    missing = sorted(REQUIRED_KEYS - data.keys())
    if missing:
        raise SchemaError(f"missing required keys: {', '.join(missing)}")

    category = data["category"]
    if category not in ALLOWED_CATEGORIES:
        raise SchemaError(f"invalid category: {category!r}")

    severity = data["severity"]
    if severity not in ALLOWED_SEVERITIES:
        raise SchemaError(f"invalid severity: {severity!r}")

    for key in ("root_cause", "fix"):
        if not isinstance(data[key], str) or not data[key].strip():
            raise SchemaError(f"{key} must be a non-empty string")

    evidence = data["evidence"]
    if not isinstance(evidence, list) or not evidence:
        raise SchemaError("evidence must be a non-empty list")
    if not all(isinstance(item, str) and item.strip() for item in evidence):
        raise SchemaError("evidence items must be non-empty strings")

    confidence = data["confidence"]
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        raise SchemaError("confidence must be a number between 0 and 1")
    if not 0 <= float(confidence) <= 1:
        raise SchemaError("confidence must be between 0 and 1")

    return data


def evaluate_response(case: EvalCase, prompt_version: str, response_text: str) -> EvalResult:
    try:
        parsed = parse_triage_response(response_text)
    except SchemaError as exc:
        return EvalResult(
            case_id=case.case_id,
            prompt_version=prompt_version,
            passed=False,
            schema_ok=False,
            expected_category=case.expected_category,
            actual_category="-",
            missing_evidence=case.required_evidence,
            error=str(exc),
        )

    actual_category = parsed["category"]
    evidence_text = " ".join(
        [parsed["root_cause"], parsed["fix"], *parsed["evidence"]]
    ).lower()
    missing_evidence = tuple(
        term for term in case.required_evidence if term.lower() not in evidence_text
    )
    passed = actual_category == case.expected_category and not missing_evidence
    return EvalResult(
        case_id=case.case_id,
        prompt_version=prompt_version,
        passed=passed,
        schema_ok=True,
        expected_category=case.expected_category,
        actual_category=actual_category,
        missing_evidence=missing_evidence,
        error="",
    )


def write_report(results: list[EvalResult], out_path: Path) -> None:
    passed = sum(1 for result in results if result.passed)
    lines = [
        "# Nemotron Debug Evaluation Report",
        "",
        f"- Cases: {len(results)}",
        f"- Passed: {passed}",
        f"- Pass rate: {passed / max(len(results), 1):.0%}",
        "",
        "| Case | Prompt | Result | Schema | Expected | Actual | Missing evidence | Error |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for result in results:
        lines.append(
            "| "
            + " | ".join(
                [
                    result.case_id,
                    result.prompt_version,
                    "PASS" if result.passed else "FAIL",
                    "OK" if result.schema_ok else "BAD",
                    result.expected_category,
                    result.actual_category,
                    ", ".join(result.missing_evidence) or "-",
                    result.error.replace("|", "\\|") or "-",
                ]
            )
            + " |"
        )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

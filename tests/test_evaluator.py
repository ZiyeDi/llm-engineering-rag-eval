from pathlib import Path
import unittest

from nemotron_debug.evaluator import (
    evaluate_response,
    load_cases,
    parse_triage_response,
    SchemaError,
)
from nemotron_debug.fixtures import FIXTURE_OUTPUTS


ROOT = Path(__file__).resolve().parents[1]


class EvaluatorTests(unittest.TestCase):
    def test_v0_fixture_reproduces_schema_failure(self) -> None:
        cases = load_cases(ROOT / "eval" / "cases.jsonl")
        for case in cases:
            result = evaluate_response(case, "v0", FIXTURE_OUTPUTS["v0"][case.case_id])
            self.assertFalse(result.passed)
            self.assertFalse(result.schema_ok)

    def test_v1_fixture_passes_contract(self) -> None:
        cases = load_cases(ROOT / "eval" / "cases.jsonl")
        for case in cases:
            result = evaluate_response(case, "v1", FIXTURE_OUTPUTS["v1"][case.case_id])
            self.assertTrue(result.passed, result)
            self.assertTrue(result.schema_ok)

    def test_confidence_must_be_numeric(self) -> None:
        bad = """{
  "category": "runtime_error",
  "severity": "high",
  "root_cause": "CUDA out of memory.",
  "fix": "Reduce batch size.",
  "evidence": ["CUDA out of memory"],
  "confidence": "high"
}"""
        with self.assertRaises(SchemaError):
            parse_triage_response(bad)


if __name__ == "__main__":
    unittest.main()

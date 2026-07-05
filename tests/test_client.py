import unittest

from nemotron_debug.client import DEFAULT_MODEL, build_payload
from nemotron_debug.feature import build_triage_messages


class ClientTests(unittest.TestCase):
    def test_payload_uses_nvidia_nemotron_model(self) -> None:
        payload = build_payload(
            [{"role": "user", "content": "hello"}],
            temperature=0.0,
            max_tokens=32,
        )
        self.assertEqual(payload["model"], DEFAULT_MODEL)
        self.assertEqual(payload["stream"], False)
        self.assertEqual(payload["messages"][0]["role"], "user")

    def test_v1_prompt_requires_strict_json(self) -> None:
        messages = build_triage_messages("ERROR CUDA out of memory", prompt_version="v1")
        self.assertEqual(messages[0].role, "system")
        self.assertIn("Return exactly one JSON object", messages[0].content)
        self.assertIn("CUDA out of memory", messages[1].content)


if __name__ == "__main__":
    unittest.main()

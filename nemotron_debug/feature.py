from __future__ import annotations

from pathlib import Path

from .client import ChatMessage, NvidiaNIMClient


ROOT = Path(__file__).resolve().parents[1]
PROMPT_FILES = {
    "v0": ROOT / "prompts" / "v0_buggy_system.txt",
    "v1": ROOT / "prompts" / "v1_strict_json_system.txt",
}


def load_system_prompt(version: str) -> str:
    try:
        path = PROMPT_FILES[version]
    except KeyError as exc:
        raise ValueError(f"Unknown prompt version: {version}") from exc
    return path.read_text(encoding="utf-8").strip()


def build_triage_messages(log_text: str, prompt_version: str = "v1") -> list[ChatMessage]:
    system_prompt = load_system_prompt(prompt_version)
    user_prompt = (
        "Triage the following engineering log. Return the requested JSON only.\n\n"
        "LOG:\n"
        "```text\n"
        f"{log_text.strip()}\n"
        "```"
    )
    return [
        ChatMessage(role="system", content=system_prompt),
        ChatMessage(role="user", content=user_prompt),
    ]


def triage_log(client: NvidiaNIMClient, log_text: str, prompt_version: str = "v1") -> str:
    messages = build_triage_messages(log_text, prompt_version=prompt_version)
    return client.chat(messages)

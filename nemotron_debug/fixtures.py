from __future__ import annotations


FIXTURE_OUTPUTS: dict[str, dict[str, str]] = {
    "v0": {
        "cuda_oom": """The issue is a GPU memory problem. Here is the JSON:

```json
{
  "category": "runtime_error",
  "severity": "high",
  "root_cause": "The CUDA allocator ran out of memory during batched inference.",
  "fix": "Reduce batch size or max tokens.",
  "evidence": ["CUDA out of memory", "batch size"],
  "confidence": "high"
}
```""",
        "nim_auth": """This looks like an authentication issue.
{
  "category": "auth_error",
  "severity": "medium",
  "root_cause": "The request returned HTTP 401 because the API key was missing or invalid.",
  "fix": "Set NVIDIA_API_KEY before calling the NIM endpoint.",
  "evidence": ["401", "NVIDIA_API_KEY"],
  "confidence": 0.91
}""",
        "tool_schema": """```json
{
  "category": "tool_call_schema_error",
  "severity": "medium",
  "root_cause": "The model answered with plain text instead of the required tool-call JSON.",
  "fix": "Use a stricter schema prompt and validate the response.",
  "evidence": ["plain text", "tool call"],
  "confidence": 0.84
}
```""",
    },
    "v1": {
        "cuda_oom": """{
  "category": "runtime_error",
  "severity": "high",
  "root_cause": "CUDA out of memory occurred during batched inference.",
  "fix": "Reduce batch size or max tokens and verify GPU memory headroom before retrying.",
  "evidence": ["CUDA out of memory", "batch size"],
  "confidence": 0.88
}""",
        "nim_auth": """{
  "category": "auth_error",
  "severity": "medium",
  "root_cause": "The NIM request returned HTTP 401 because NVIDIA_API_KEY was missing or invalid.",
  "fix": "Set NVIDIA_API_KEY to a valid build.nvidia.com API key before calling the endpoint.",
  "evidence": ["401", "NVIDIA_API_KEY"],
  "confidence": 0.92
}""",
        "tool_schema": """{
  "category": "tool_call_schema_error",
  "severity": "medium",
  "root_cause": "The agent step expected tool-call JSON but received plain text.",
  "fix": "Use the strict JSON prompt and reject responses that do not satisfy the schema.",
  "evidence": ["tool call", "plain text"],
  "confidence": 0.86
}""",
    },
}

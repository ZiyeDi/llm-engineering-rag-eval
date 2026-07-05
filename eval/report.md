# Nemotron Debug Evaluation Report

- Cases: 6
- Passed: 3
- Pass rate: 50%

| Case | Prompt | Result | Schema | Expected | Actual | Missing evidence | Error |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cuda_oom | v0 | FAIL | BAD | runtime_error | - | CUDA out of memory, batch size | response must start with a JSON object, not prose or Markdown |
| nim_auth | v0 | FAIL | BAD | auth_error | - | 401, NVIDIA_API_KEY | response must start with a JSON object, not prose or Markdown |
| tool_schema | v0 | FAIL | BAD | tool_call_schema_error | - | tool call, plain text | response must start with a JSON object, not prose or Markdown |
| cuda_oom | v1 | PASS | OK | runtime_error | runtime_error | - | - |
| nim_auth | v1 | PASS | OK | auth_error | auth_error | - | - |
| tool_schema | v1 | PASS | OK | tool_call_schema_error | tool_call_schema_error | - | - |

# Debug Incident: NVIDIA Nemotron Tool-Call JSON Drift

## Context

The LLM-backed feature is an engineering log triage agent. It sends CI, CUDA, NIM, or agent logs to NVIDIA
Nemotron and expects one strict JSON object that downstream tools can parse.

## Failure

The first prompt, `v0_buggy_system.txt`, asked for JSON but also said the assistant could explain reasoning if
useful. In fixture reproduction, the model-style output wrapped JSON in Markdown fences, added prose before the
object, or emitted `"confidence": "high"` as a string.

That is a production-shaped LLM bug: the answer looks useful to a human, but the tool contract fails.

## Investigation

I debugged the failure by separating three layers:

1. Prompt contract: Did the system message explicitly ban prose and Markdown?
2. Parser contract: Did the downstream parser require a JSON object, or did it silently accept loose text?
3. Evaluation contract: Did regression tests check schema validity, category, and log evidence?

The root cause was not only "the model made a mistake." The feature boundary was underspecified.

## Fix

The current `v1_strict_json_system.txt` prompt:

- requires exactly one JSON object;
- bans Markdown fences and prose;
- defines enum values for category and severity;
- requires `confidence` to be a number between 0 and 1;
- requires evidence phrases copied from the log.

The evaluator then enforces the same contract in code. A response must parse as JSON and satisfy schema,
category, and evidence checks before it can pass.

## Result

`fixture-eval` reproduces the old failure and the fix:

- `v0`: 0/3 pass because all outputs break the strict parser contract.
- `v1`: 3/3 pass because outputs satisfy JSON, schema, category, and evidence checks.

This is the debugging story to tell in an interview: I used NVIDIA's published Nemotron model as the LLM
backend, found a tool-contract drift failure, then added prompt constraints, schema validation, and evaluation
gates to make the feature reliable.

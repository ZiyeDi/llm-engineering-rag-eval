# NVIDIA Nemotron LLM Debug Harness

This repository is a debugging project built around NVIDIA's published Nemotron LLM family, specifically
`nvidia/llama-3.1-nemotron-nano-8b-v1` as exposed through NVIDIA NIM / build.nvidia.com and published on
Hugging Face by NVIDIA.

It targets this hiring signal:

> Hands-on experience applying LLMs to engineering problems: agents, MCP, RAG, or evaluation pipelines.
> Have shipped an LLM-backed feature in production and can tell us about a time you had to debug one.

## What Was Found

The selected NVIDIA LLM is:

- Model: `nvidia/llama-3.1-nemotron-nano-8b-v1`
- Provider: NVIDIA
- Official API style: OpenAI-compatible NVIDIA NIM chat completions endpoint
- Intended strengths in the public model card: RAG, tool calling, reasoning, roleplay, and instruction following

Source notes are stored in [`research/nvidia-nemotron-source.md`](research/nvidia-nemotron-source.md).
Primary references: [NVIDIA Build model page](https://build.nvidia.com/nvidia/llama-3_1-nemotron-nano-8b-v1),
[NVIDIA NIM API reference](https://docs.nvidia.com/nim/large-language-models/latest/api-reference.html), and
[NVIDIA's Hugging Face model card](https://huggingface.co/nvidia/Llama-3.1-Nemotron-Nano-8B-v1).

## LLM-Backed Feature

The feature is an **engineering log triage agent** backed by NVIDIA Nemotron.

Given a CUDA, NIM, CI, or agent/tool-call failure log, it asks the LLM to return strict JSON:

```json
{
  "category": "runtime_error",
  "severity": "high",
  "root_cause": "CUDA out of memory during batched inference",
  "fix": "Reduce batch size or max tokens; verify GPU memory headroom.",
  "evidence": ["CUDA out of memory", "batch size"],
  "confidence": 0.86
}
```

The engineering problem is not just "call an LLM." The project tests whether the model can stay inside a
machine-readable tool contract, which is a common production failure mode for agentic and tool-calling systems.

## Debugged Failure

The debug incident is **JSON/tool-call contract drift**:

- `v0` prompt asked for JSON but the model-style output included prose, Markdown fences, and a string confidence.
- The downstream parser could not reliably consume the response.
- `v1` prompt tightened the schema, banned Markdown wrapping, added category constraints, and paired that with
  schema validation plus evaluation gates.

The incident write-up is in [`debug/incident-tool-call-json-drift.md`](debug/incident-tool-call-json-drift.md).

## Run Without Secrets

Fixture evaluation reproduces the bug and the fix without an API key:

```bash
python -m unittest discover -s tests
python -m nemotron_debug fixture-eval --report eval/report.md
```

## Run Against NVIDIA NIM

To call NVIDIA's hosted NIM endpoint, set an API key from build.nvidia.com:

```bash
set NVIDIA_API_KEY=your_key_here
python -m nemotron_debug live-eval --prompt-version v1 --report eval/live-report.md
```

You can also triage a single log:

```bash
python -m nemotron_debug triage --log-file examples/cuda_oom.log --prompt-version v1
```

The default endpoint is `https://integrate.api.nvidia.com/v1` and the default model is
`nvidia/llama-3.1-nemotron-nano-8b-v1`.

## Repository Layout

```text
nemotron_debug/
  client.py          # NVIDIA NIM OpenAI-compatible chat client
  feature.py         # engineering-log triage message builder
  evaluator.py       # strict JSON schema checks and report writer
  fixtures.py        # reproducible v0 failure / v1 fixed outputs
prompts/
  v0_buggy_system.txt
  v1_strict_json_system.txt
eval/
  cases.jsonl
  report.md
debug/
  incident-tool-call-json-drift.md
research/
  nvidia-nemotron-source.md
examples/
  cuda_oom.log
```

## Interview Talking Points

- I selected NVIDIA's published Nemotron Nano 8B model and wrapped it as a real LLM-backed engineering feature.
- The feature triages engineering logs into a strict JSON tool contract.
- I reproduced a common LLM production bug: valid-looking prose that breaks downstream parsers.
- I fixed it with prompt constraints, schema validation, eval cases, and a regression report.
- The project can run in fixture mode without secrets or against NVIDIA NIM with `NVIDIA_API_KEY`.

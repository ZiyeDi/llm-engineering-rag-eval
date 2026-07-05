# LLM Engineering RAG + Evaluation Pipeline

This repository is a production-style LLM engineering project for AI chip and neuromorphic-device notes.
It demonstrates hands-on experience applying LLM patterns to engineering problems: retrieval-augmented
generation (RAG), an agent-style workflow, traceable citations, evaluation, and a documented debugging incident.

## Why This Project Exists

Target hiring signal:

> Hands-on experience applying LLMs to engineering problems: agents, MCP, RAG, or evaluation pipelines.
> Have shipped an LLM-backed feature in production and can tell us about a time you had to debug one.

This project is designed as a GitHub-published engineering artifact that can be discussed honestly in an
interview. It ships a runnable RAG feature, an evaluation pipeline, and a concrete debug write-up about citation
drift in a RAG system.

## Feature

The feature is an **AI chip engineering RAG copilot**. Given a question, it:

1. Rewrites the engineering query with domain terms.
2. Retrieves relevant chunks from an AI chip / neuromorphic-device corpus.
3. Generates a grounded answer with citations.
4. Emits a trace containing retrieval scores, matched terms, source coverage, warnings, and citations.
5. Runs evaluation cases that check both answer terms and citation sources.

The default generator is deterministic so the project runs without secrets. The architecture mirrors a real
LLM-backed feature boundary: retrieved context is passed through a generator interface, citations are required,
and the quality gates evaluate groundedness rather than only fluency.

## Architecture

```text
question
  |
  v
query rewrite -----> TF-IDF retriever -----> top-k chunks
  |                         |                    |
  |                         v                    v
  |                  source coverage       grounded generator
  |                                             |
  v                                             v
trace JSON <----------------------------- cited answer
  |
  v
evaluation pipeline: expected sources + required terms + warning checks
```

## Quick Start

```bash
python -m unittest discover -s tests
python -m chiprag answer "What shows AI chip software-hardware co-design experience?" --trace trace.json
python -m chiprag evaluate --report eval/report.md
```

Example answer:

```text
The resume target is AI chip software-hardware co-design. Tools and languages include Verilog-A,
MATLAB, Python, Linux, SPICE and circuit simulation... [ai-chip-skills.md#1]
```

## Evaluation

The evaluation data lives in [`eval/questions.jsonl`](eval/questions.jsonl). Each case defines:

- `question`
- `expected_sources`
- `required_terms`

The evaluator fails a case when the answer lacks required terms or does not cite the expected source. This is
important because many RAG failures sound fluent but cite the wrong document.

Generate the report:

```bash
python -m chiprag evaluate --report eval/report.md
```

## Debugging Story

See [`debug/incident-rag-citation-drift.md`](debug/incident-rag-citation-drift.md).

Short version:

- **Symptom:** an answer to an AI chip co-design question cited patent text instead of the skill-stack document.
- **Root cause:** generic words such as "system" and "adaptive" overpowered concrete engineering terms.
- **Fix:** query expansion for AI chip terms, source coverage in traces, and evaluation checks for expected citation sources.
- **Lesson:** debug retrieval, chunking, source attribution, and evaluation labels before blaming the generator.

## Repository Layout

```text
chiprag/
  agent.py          # agent-style query rewrite, retrieval, generation, trace
  corpus.py         # document loading and chunking
  retrieval.py      # dependency-free TF-IDF retrieval
  llm.py            # grounded generator boundary
  evaluation.py     # quality gates and markdown report
corpus/             # AI chip and neuromorphic engineering notes
eval/               # JSONL evaluation cases and generated report
debug/              # debugging incident write-up
tests/              # unit tests for retrieval behavior
```

## Interview Talking Points

- I built a RAG-style engineering assistant for AI chip and neuromorphic-device notes.
- The feature returns cited answers and saves traces, so debugging is based on retrieval evidence rather than vibes.
- I added an evaluation pipeline that checks expected sources, required technical terms, and warning flags.
- A real failure mode was citation drift: the answer looked plausible but cited the wrong source. I fixed it by adding query expansion, source coverage, and expected-source evaluation.
- The same pattern can be extended to an MCP server by exposing retrieval, answer generation, and evaluation as tools.

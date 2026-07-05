# Debug Incident: RAG Citation Drift

## Context

The feature is an engineering RAG assistant for AI chip and neuromorphic-device notes. The desired behavior is not merely a fluent answer; each answer must cite the document chunks that justify the claim.

## Failure

An early retrieval pass answered:

> "The project shows adaptive systems and non-stationary signal control..."

That sounded relevant, but the trace showed the top citation was `patents.md` for a question about AI chip software-hardware co-design. The answer should have cited `ai-chip-skills.md`.

## Investigation

I inspected the trace rather than only reading the final answer:

- Rewritten query did not include concrete engineering terms such as `RTL`, `DFT`, `SPICE`, `Verilog-A`, or `memory hierarchy`.
- The patent document matched generic words like `system`, `adaptive`, and `signal`.
- The answer generator had no way to know that the retrieved context was the wrong engineering slice.
- The evaluation set only checked keywords at first, so a plausible answer could pass without the right source.

## Fix

The current version adds:

- Query expansion for AI chip terms, including memory hierarchy, near-memory/in-memory computing, RTL, DFT, SPICE, and accelerator context.
- Source coverage in the trace so the dominant document is visible.
- Evaluation checks for expected citation source and required answer terms.
- Warnings for low retrieval confidence.

## Result

The evaluation pipeline now catches source drift, not just missing keywords. This mirrors a production LLM debugging lesson: if a RAG feature fails, inspect retrieval, chunking, source attribution, and evaluation labels before blaming the generator.


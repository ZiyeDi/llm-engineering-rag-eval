# RAG Debugging Incident: Citation Drift

Incident summary: an early RAG prototype answered AI chip skill questions with correct-sounding language but cited the wrong document. The answer pulled patent text into questions about the ASIC and modeling skill stack.

Symptom: the answer mentioned adaptive systems and patents when the expected source was ai-chip-skills.md. The qualitative answer looked plausible, but citation precision dropped and the evaluation report failed the expected-source check.

Root cause: chunking treated every paragraph as equally relevant and the query "AI chip engineering" matched generic words such as "system" and "adaptive" in the patent document. There was no source-coverage check, so a grounded-looking answer could still cite the wrong context.

Fix: the retriever now reports source coverage, the query rewriter expands engineering terms such as AI chip, memory hierarchy, RTL, DFT, SPICE, and in-memory computing, and the evaluation pipeline checks expected citation sources and required answer terms.

Lesson: the bug was not a model-generation problem first; it was a retrieval observability problem. The useful debug artifact was a trace containing rewritten query terms, retrieval scores, matched terms, source coverage, generated answer, citations, and warnings.


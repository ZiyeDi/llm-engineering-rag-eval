from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

from .corpus import chunk_documents, load_documents
from .llm import GeneratedAnswer, GroundedEngineeringGenerator
from .retrieval import RetrievalHit, TfidfRetriever, coverage_by_source


@dataclass(frozen=True)
class AgentTrace:
    question: str
    rewritten_query: str
    retrieval_hits: list[dict[str, object]]
    source_coverage: dict[str, float]
    answer: str
    citations: tuple[str, ...]
    warnings: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


class EngineeringRagAgent:
    def __init__(self, corpus_dir: Path):
        docs = load_documents(corpus_dir)
        chunks = chunk_documents(docs)
        self.retriever = TfidfRetriever(chunks)
        self.generator = GroundedEngineeringGenerator()

    def answer(self, question: str, k: int = 4) -> AgentTrace:
        rewritten = rewrite_query(question)
        hits = self.retriever.search(rewritten, k=k)
        generated = self.generator.generate(question, hits)
        return AgentTrace(
            question=question,
            rewritten_query=rewritten,
            retrieval_hits=[_hit_to_dict(hit) for hit in hits],
            source_coverage=coverage_by_source(hits),
            answer=generated.answer,
            citations=generated.citations,
            warnings=generated.warnings,
        )


def rewrite_query(question: str) -> str:
    synonyms = {
        "ai chip": "AI chip accelerator memory hierarchy near-memory in-memory computing",
        "debug": "debug incident evaluation trace citation regression",
        "patent": "patent invention ZL neuromorphic adaptive system",
        "rhythm": "theta gamma phase amplitude coupling QNC quantum neural circuit",
    }
    lowered = question.lower()
    expansions = [value for key, value in synonyms.items() if key in lowered]
    return " ".join([question, *expansions]).strip()


def _hit_to_dict(hit: RetrievalHit) -> dict[str, object]:
    return {
        "chunk_id": hit.chunk.chunk_id,
        "source": hit.chunk.source,
        "title": hit.chunk.title,
        "score": round(hit.score, 5),
        "matched_terms": hit.matched_terms,
        "text_preview": hit.chunk.text[:260],
    }


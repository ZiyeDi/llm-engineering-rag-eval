from __future__ import annotations

from dataclasses import dataclass
import re

from .retrieval import RetrievalHit


@dataclass(frozen=True)
class GeneratedAnswer:
    answer: str
    citations: tuple[str, ...]
    warnings: tuple[str, ...] = ()


class GroundedEngineeringGenerator:
    """Deterministic grounded generator used when no external LLM gateway is configured.

    The production pattern is the same as an LLM-backed feature: retrieved context is passed
    through a generator boundary, citations are required, and warnings are emitted when the
    context is weak. This keeps the repository runnable without secrets while preserving the
    debugging and evaluation surfaces that matter in real LLM systems.
    """

    def generate(self, question: str, hits: list[RetrievalHit]) -> GeneratedAnswer:
        if not hits:
            return GeneratedAnswer(
                answer="I do not have enough retrieved engineering context to answer this question.",
                citations=(),
                warnings=("no_retrieval_hits",),
            )

        citations = tuple(hit.chunk.chunk_id for hit in hits[:3])
        warnings: list[str] = []
        if hits[0].score < 0.015:
            warnings.append("low_retrieval_confidence")

        facts = []
        for hit in hits[:3]:
            facts.extend(_select_evidence(question, hit.chunk.text, limit=2))

        deduped: list[str] = []
        for fact in facts:
            if fact not in deduped:
                deduped.append(fact)

        if not deduped:
            deduped.append(hits[0].chunk.text.splitlines()[0])

        answer = " ".join(deduped[:5])
        answer += " " + " ".join(f"[{citation}]" for citation in citations)
        return GeneratedAnswer(answer=answer, citations=citations, warnings=tuple(warnings))


def _select_evidence(question: str, text: str, limit: int) -> list[str]:
    if "patent" in question.lower():
        patent_lines = [
            part.strip().replace("\n", " ")
            for part in text.split("\n\n")
            if part.strip().lower().startswith("patent:")
        ]
        if patent_lines:
            return patent_lines

    query_terms = {term.lower() for term in re.findall(r"[a-zA-Z0-9_+\-.]+", question)}
    paragraphs = [part.strip() for part in text.split("\n\n") if part.strip()]
    scored: list[tuple[int, int, str]] = []
    for index, paragraph in enumerate(paragraphs):
        clean = re.sub(r"^#+\s*", "", paragraph.replace("\n", " "))
        terms = {term.lower() for term in re.findall(r"[a-zA-Z0-9_+\-.]+", clean)}
        overlap = len(query_terms & terms)
        technical_bonus = len(
            terms
            & {
                "verilog-a",
                "spice",
                "rtl",
                "dft",
                "2t1r",
                "zl202610337336.x",
                "zl202610337285.0",
                "query",
                "rewriter",
            }
        )
        scored.append((overlap + technical_bonus, -index, clean))
    scored.sort(key=lambda item: item[0], reverse=True)
    selected = [paragraph for score, _, paragraph in scored[:limit] if score > 0]
    if selected:
        return selected
    return [re.sub(r"^#+\s*", "", paragraph.replace("\n", " ")) for paragraph in paragraphs[:limit]]

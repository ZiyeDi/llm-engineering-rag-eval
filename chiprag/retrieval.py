from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
import math
import re

from .corpus import Chunk


TOKEN_RE = re.compile(r"[a-zA-Z0-9_+\-.]+|[\u4e00-\u9fff]")


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_RE.findall(text)]


@dataclass(frozen=True)
class RetrievalHit:
    chunk: Chunk
    score: float
    matched_terms: tuple[str, ...]


class TfidfRetriever:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.doc_freq: Counter[str] = Counter()
        self.term_freqs: list[Counter[str]] = []
        for chunk in chunks:
            tf = Counter(tokenize(chunk.title + "\n" + chunk.text))
            self.term_freqs.append(tf)
            self.doc_freq.update(tf.keys())
        self.total_docs = max(len(chunks), 1)

    def search(self, query: str, k: int = 4) -> list[RetrievalHit]:
        query_terms = Counter(tokenize(query))
        if not query_terms:
            return []

        hits: list[RetrievalHit] = []
        for chunk, tf in zip(self.chunks, self.term_freqs):
            score = 0.0
            matched: list[str] = []
            for term, q_count in query_terms.items():
                if term not in tf:
                    continue
                idf = math.log((1 + self.total_docs) / (1 + self.doc_freq[term])) + 1
                score += q_count * (1 + math.log(tf[term])) * idf
                matched.append(term)
            if score:
                length_norm = math.sqrt(sum(v * v for v in tf.values())) or 1.0
                hits.append(RetrievalHit(chunk=chunk, score=score / length_norm, matched_terms=tuple(matched)))

        hits.sort(key=lambda hit: hit.score, reverse=True)
        return hits[:k]


def coverage_by_source(hits: list[RetrievalHit]) -> dict[str, float]:
    scores: dict[str, float] = defaultdict(float)
    for hit in hits:
        scores[hit.chunk.source] += hit.score
    return dict(sorted(scores.items(), key=lambda item: item[1], reverse=True))


from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Document:
    source: str
    title: str
    text: str


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    source: str
    title: str
    text: str


def load_documents(corpus_dir: Path) -> list[Document]:
    documents: list[Document] = []
    for path in sorted(corpus_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8").strip()
        title = path.stem.replace("-", " ").title()
        for line in text.splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
                break
        documents.append(Document(source=path.name, title=title, text=text))
    return documents


def chunk_documents(documents: list[Document], max_chars: int = 900) -> list[Chunk]:
    chunks: list[Chunk] = []
    for doc in documents:
        paragraphs = [part.strip() for part in doc.text.split("\n\n") if part.strip()]
        bucket: list[str] = []
        bucket_len = 0
        index = 1

        def flush() -> None:
            nonlocal bucket, bucket_len, index
            if not bucket:
                return
            chunks.append(
                Chunk(
                    chunk_id=f"{doc.source}#{index}",
                    source=doc.source,
                    title=doc.title,
                    text="\n\n".join(bucket),
                )
            )
            bucket = []
            bucket_len = 0
            index += 1

        for paragraph in paragraphs:
            paragraph_len = len(paragraph)
            if bucket and bucket_len + paragraph_len > max_chars:
                flush()
            bucket.append(paragraph)
            bucket_len += paragraph_len
        flush()
    return chunks


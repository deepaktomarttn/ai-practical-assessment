"""Markdown chunking for the RAG knowledge pack."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class KnowledgeChunk:
    """A retrievable slice of policy/FAQ documentation."""

    chunk_id: str
    source_file: str
    heading: str
    text: str


def chunk_markdown_file(path: Path, *, max_chars: int = 900) -> list[KnowledgeChunk]:
    """Split a markdown file into heading-aware chunks."""
    raw = path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    chunks: list[KnowledgeChunk] = []
    heading = path.stem
    buffer: list[str] = []

    def flush(part_index: int) -> None:
        if not buffer:
            return
        body = "\n".join(buffer).strip()
        if not body:
            buffer.clear()
            return
        chunks.append(
            KnowledgeChunk(
                chunk_id=f"{path.name}:{part_index}",
                source_file=path.name,
                heading=heading,
                text=body,
            )
        )
        buffer.clear()

    part = 0
    for line in lines:
        if line.startswith("#"):
            flush(part)
            part += 1
            heading = line.lstrip("#").strip()
            continue
        buffer.append(line)
        joined = "\n".join(buffer)
        if len(joined) >= max_chars and line.strip() == "":
            flush(part)
            part += 1

    flush(part)
    return chunks


def load_knowledge_chunks(knowledge_dir: Path) -> list[KnowledgeChunk]:
    """Load and chunk all ``*.md`` files except evaluation-only docs."""
    if not knowledge_dir.is_dir():
        return []

    skip = {"10_rag_evaluation_questions.md", "README.md"}
    all_chunks: list[KnowledgeChunk] = []
    for path in sorted(knowledge_dir.glob("*.md")):
        if path.name in skip:
            continue
        all_chunks.extend(chunk_markdown_file(path))
    return all_chunks

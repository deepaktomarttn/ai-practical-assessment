"""Lightweight lexical retriever for knowledge-base grounding."""

from __future__ import annotations

import json
import logging
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Protocol

from app.assistant.rag.chunking import KnowledgeChunk, load_knowledge_chunks
from app.core.paths import RAG_INDEX_DIR, RAG_KNOWLEDGE_BASE_DIR

_TOKEN = re.compile(r"[a-z0-9]+")
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RetrievalResult:
    chunk: KnowledgeChunk
    score: float


class KnowledgeRetrieverBackend(Protocol):
    def retrieve(self, query: str, *, top_k: int = 4) -> list[RetrievalResult]: ...


class LexicalKnowledgeRetriever:
    """Scores chunks by token overlap (offline fallback)."""

    def __init__(self, chunks: list[KnowledgeChunk]) -> None:
        self._chunks = chunks

    @classmethod
    def from_knowledge_dir(
        cls, knowledge_dir: Path | None = None
    ) -> LexicalKnowledgeRetriever:
        directory = knowledge_dir or RAG_KNOWLEDGE_BASE_DIR
        return cls(load_knowledge_chunks(directory))

    def retrieve(self, query: str, *, top_k: int = 4) -> list[RetrievalResult]:
        tokens = _tokenize(query)
        tokens |= _expand_query_tokens(query)
        if not tokens or not self._chunks:
            return []

        scored: list[RetrievalResult] = []
        for chunk in self._chunks:
            chunk_tokens = _tokenize(chunk.text)
            chunk_tokens |= _tokenize(chunk.heading)
            if chunk.source_file.startswith("02_priority"):
                chunk_tokens |= {"sla", "policy", "resolution"}
            if not chunk_tokens:
                continue
            overlap = len(tokens & chunk_tokens)
            density = overlap / max(len(tokens), 1)
            if overlap == 0:
                continue
            scored.append(RetrievalResult(chunk=chunk, score=float(overlap + density)))
        scored.sort(key=lambda item: item.score, reverse=True)
        return scored[:top_k]

    def persist_index(self, path: Path | None = None) -> Path:
        """Write chunk metadata to disk (ingestion artifact, not a vector DB)."""
        target = path or (RAG_INDEX_DIR / "chunks.json")
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = [asdict(chunk) for chunk in self._chunks]
        target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return target


def _tokenize(text: str) -> set[str]:
    return set(_TOKEN.findall(text.lower()))


def _expand_query_tokens(query: str) -> set[str]:
    lowered = query.lower()
    extra: set[str] = set()
    if "sla" in lowered or "resolution" in lowered:
        extra |= {"response", "priority", "target", "policy"}
    if "priority" in lowered:
        extra |= {"p1", "p2", "critical", "impact"}
    return extra


KnowledgeRetriever = LexicalKnowledgeRetriever

LEXICAL_STRONG_SCORE = 4.0
CHROMA_MIN_SCORE = 0.25

_retriever_cache: KnowledgeRetrieverBackend | None = None


def retrieve_for_query(query: str, *, top_k: int = 4) -> list[RetrievalResult]:
    """Retrieve KB chunks; lexical-first avoids Gemini embed on typical policy FAQs."""
    from app.core.config import settings

    lexical = LexicalKnowledgeRetriever.from_knowledge_dir()
    lexical_hits = lexical.retrieve(query, top_k=top_k)
    if (
        settings.assistant_rag_lexical_first
        and lexical_hits
        and lexical_hits[0].score >= LEXICAL_STRONG_SCORE
    ):
        logger.info(
            "RAG lexical-first hit score=%.2f source=%s",
            lexical_hits[0].score,
            lexical_hits[0].chunk.source_file,
        )
        return lexical_hits

    retriever = get_knowledge_retriever()
    if isinstance(retriever, LexicalKnowledgeRetriever):
        return lexical_hits

    chroma_hits = retriever.retrieve(query, top_k=top_k)
    return chroma_hits if chroma_hits else lexical_hits


def filter_weak_retrieval_results(
    results: list[RetrievalResult],
) -> list[RetrievalResult]:
    """Drop low-confidence lexical or Chroma hits."""
    if not results:
        return results
    top = results[0].score
    if top >= 1.0 and top < LEXICAL_STRONG_SCORE:
        return []
    if top < 1.0 and top < CHROMA_MIN_SCORE:
        return []
    return results


def get_knowledge_retriever() -> KnowledgeRetrieverBackend:
    """Return Chroma retriever when configured and populated, else lexical fallback."""
    global _retriever_cache
    if _retriever_cache is not None:
        return _retriever_cache

    from app.core.config import settings

    if settings.assistant_rag_backend == "chroma":
        try:
            from app.assistant.rag.chroma_store import ChromaKnowledgeRetriever

            chroma = ChromaKnowledgeRetriever.from_persist_dir()
            if chroma._collection.count() > 0:
                logger.info(
                    "RAG using Chroma collection count=%s", chroma._collection.count()
                )
                _retriever_cache = chroma
                return _retriever_cache
        except Exception:
            logger.warning(
                "Chroma retriever unavailable; falling back to lexical search.",
                exc_info=True,
            )

    logger.info("RAG using lexical retriever")
    _retriever_cache = LexicalKnowledgeRetriever.from_knowledge_dir()
    return _retriever_cache


def reset_retriever_cache() -> None:
    """Clear cached retriever (tests)."""
    global _retriever_cache
    _retriever_cache = None

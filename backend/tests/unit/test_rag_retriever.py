"""RAG chunking and retrieval tests."""

from pathlib import Path

from app.assistant.rag.chunking import load_knowledge_chunks
from app.assistant.rag.retriever import LexicalKnowledgeRetriever
from app.core.paths import RAG_KNOWLEDGE_BASE_DIR


def test_knowledge_pack_loads_chunks() -> None:
    chunks = load_knowledge_chunks(RAG_KNOWLEDGE_BASE_DIR)
    assert len(chunks) >= 5


def test_sla_question_retrieves_policy_chunk() -> None:
    retriever = LexicalKnowledgeRetriever.from_knowledge_dir(RAG_KNOWLEDGE_BASE_DIR)
    results = retriever.retrieve("What is your ticket resolution or SLA policy?")
    assert results
    combined = " ".join(r.chunk.text.lower() for r in results)
    assert any(
        term in combined
        for term in ("response", "priority", "resolution", "business", "sla")
    )


def test_unknown_topic_returns_empty() -> None:
    retriever = LexicalKnowledgeRetriever.from_knowledge_dir(RAG_KNOWLEDGE_BASE_DIR)
    results = retriever.retrieve("xyzzy quantum flarbax pricing 99999")
    assert len(results) == 0


def test_persist_index_writes_file(tmp_path: Path) -> None:
    retriever = LexicalKnowledgeRetriever.from_knowledge_dir(RAG_KNOWLEDGE_BASE_DIR)
    path = retriever.persist_index(tmp_path / "chunks.json")
    assert path.exists()

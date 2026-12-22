#!/usr/bin/env python3
"""Ingest the synthetic RAG knowledge pack (chunks.json + Chroma embeddings)."""

from __future__ import annotations

import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.assistant.rag.chroma_store import ingest_chroma_index
from app.assistant.rag.embeddings import build_embedding_provider
from app.assistant.rag.retriever import LexicalKnowledgeRetriever, reset_retriever_cache
from app.core.paths import RAG_KNOWLEDGE_BASE_DIR


def main() -> None:
    lexical = LexicalKnowledgeRetriever.from_knowledge_dir(RAG_KNOWLEDGE_BASE_DIR)
    chunk_path = lexical.persist_index()
    print(f"Wrote {len(lexical._chunks)} chunks -> {chunk_path}")

    embedder = build_embedding_provider()
    embedder_name = type(embedder).__name__
    count = ingest_chroma_index()
    reset_retriever_cache()
    print(f"Chroma ingest: {count} chunks using {embedder_name}")


if __name__ == "__main__":
    main()
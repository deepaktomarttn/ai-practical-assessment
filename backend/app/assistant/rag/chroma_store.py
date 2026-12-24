"""Chroma vector store for knowledge-base RAG."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, cast

import chromadb
from chromadb.api import ClientAPI
from chromadb.api.models.Collection import Collection
from chromadb.config import Settings as ChromaSettings

from app.assistant.rag.chunking import KnowledgeChunk, load_knowledge_chunks
from app.assistant.rag.embeddings import EmbeddingProvider, build_embedding_provider
from app.assistant.rag.retriever import RetrievalResult
from app.core.paths import CHROMA_PERSIST_DIR, RAG_KNOWLEDGE_BASE_DIR

logger = logging.getLogger(__name__)

COLLECTION_NAME = "support_assistant_kb"


class ChromaKnowledgeRetriever:
    """Semantic retrieval backed by a persisted Chroma collection."""

    def __init__(
        self,
        *,
        client: ClientAPI,
        collection: Collection,
        embedder: EmbeddingProvider,
    ) -> None:
        self._client = client
        self._collection = collection
        self._embedder = embedder
        self._chunks_by_id: dict[str, KnowledgeChunk] = {}

    @classmethod
    def from_persist_dir(
        cls,
        persist_dir: Path = CHROMA_PERSIST_DIR,
        embedder: EmbeddingProvider | None = None,
    ) -> ChromaKnowledgeRetriever:
        persist_dir.mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(
            path=str(persist_dir),
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        return cls(
            client=client,
            collection=collection,
            embedder=embedder or build_embedding_provider(),
        )

    def ingest_knowledge_dir(self, knowledge_dir: Path = RAG_KNOWLEDGE_BASE_DIR) -> int:
        chunks = load_knowledge_chunks(knowledge_dir)
        if not chunks:
            return 0

        self._chunks_by_id = {chunk.chunk_id: chunk for chunk in chunks}
        documents = [self._document_text(c) for c in chunks]
        embeddings = self._embedder.embed_documents(documents)
        dimension = len(embeddings[0]) if embeddings else 0

        existing_dim = self._collection.metadata.get("embedding_dimension")
        if existing_dim is not None and int(existing_dim) != dimension:
            logger.info(
                "Recreating Chroma collection (dimension %s -> %s)",
                existing_dim,
                dimension,
            )
            self._client.delete_collection(COLLECTION_NAME)
            self._collection = self._client.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine", "embedding_dimension": dimension},
            )
        elif "embedding_dimension" not in (self._collection.metadata or {}):
            self._client.delete_collection(COLLECTION_NAME)
            self._collection = self._client.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine", "embedding_dimension": dimension},
            )

        try:
            self._collection.delete(where=cast(Any, {"source": {"$ne": ""}}))
        except Exception:
            logger.debug("Chroma collection delete skipped (empty or unsupported)")

        self._collection.upsert(
            ids=[chunk.chunk_id for chunk in chunks],
            documents=[self._document_text(chunk) for chunk in chunks],
            embeddings=cast(Any, embeddings),
            metadatas=[
                {
                    "source_file": chunk.source_file,
                    "heading": chunk.heading,
                    "source": chunk.source_file,
                }
                for chunk in chunks
            ],
        )
        return len(chunks)

    def retrieve(self, query: str, *, top_k: int = 4) -> list[RetrievalResult]:
        if self._collection.count() == 0:
            return []

        query_embedding = self._embedder.embed_query(query)
        results = self._collection.query(
            query_embeddings=cast(Any, [query_embedding]),
            n_results=min(top_k, max(self._collection.count(), 1)),
        )

        ids_rows = results.get("ids")
        if not ids_rows or not ids_rows[0]:
            return []

        ids = ids_rows[0]
        distance_rows = results.get("distances") or [[]]
        distances = distance_rows[0] if distance_rows else []
        metadata_rows = results.get("metadatas") or [[]]
        metadatas = metadata_rows[0] if metadata_rows else []
        document_rows = results.get("documents") or [[]]
        documents = document_rows[0] if document_rows else []

        retrieved: list[RetrievalResult] = []
        for index, chunk_id in enumerate(ids):
            metadata = (
                dict(metadatas[index])
                if index < len(metadatas) and metadatas[index] is not None
                else {}
            )
            document = documents[index] if index < len(documents) else ""
            chunk = self._chunk_from_result(chunk_id, metadata, document)
            distance = distances[index] if index < len(distances) else 1.0
            score = max(0.0, 1.0 - float(distance))
            retrieved.append(RetrievalResult(chunk=chunk, score=score))
        logger.debug(
            "Chroma query hits=%d top_scores=%s",
            len(retrieved),
            [round(r.score, 3) for r in retrieved[:3]],
        )
        return retrieved

    def _chunk_from_result(
        self, chunk_id: str, metadata: dict[str, Any], document: str
    ) -> KnowledgeChunk:
        if chunk_id in self._chunks_by_id:
            return self._chunks_by_id[chunk_id]
        return KnowledgeChunk(
            chunk_id=chunk_id,
            source_file=str(metadata.get("source_file", "")),
            heading=str(metadata.get("heading", "")),
            text=document,
        )

    @staticmethod
    def _document_text(chunk: KnowledgeChunk) -> str:
        return f"{chunk.heading}\n{chunk.text}"


def ingest_chroma_index() -> int:
    retriever = ChromaKnowledgeRetriever.from_persist_dir()
    return retriever.ingest_knowledge_dir()

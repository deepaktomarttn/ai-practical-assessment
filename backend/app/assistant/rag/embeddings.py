"""Text embedding providers for Chroma RAG (Gemini API or deterministic local hash)."""

from __future__ import annotations

import hashlib
import logging
from abc import ABC, abstractmethod

from app.core.config import settings

logger = logging.getLogger(__name__)

EMBEDDING_DIMENSION = 256


class EmbeddingProvider(ABC):
    @abstractmethod
    def embed_documents(self, texts: list[str]) -> list[list[float]]: ...

    @abstractmethod
    def embed_query(self, text: str) -> list[float]: ...


class HashEmbeddingProvider(EmbeddingProvider):
    """Deterministic embeddings for tests and offline ingest without an API key."""

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vector(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vector(text)

    def _vector(self, text: str) -> list[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        values: list[float] = []
        while len(values) < EMBEDDING_DIMENSION:
            for byte in digest:
                values.append((byte / 255.0) * 2.0 - 1.0)
                if len(values) >= EMBEDDING_DIMENSION:
                    break
            digest = hashlib.sha256(digest).digest()
        return values


class GeminiEmbeddingProvider(EmbeddingProvider):
    """Gemini API embeddings (gemini-embedding-001; text-embedding-004 was retired)."""

    def __init__(self, api_key: str, model: str) -> None:
        from google import genai

        self._client = genai.Client(api_key=api_key)
        self._model = _normalize_embedding_model(model)
        self._query_cache: dict[str, list[float]] = {}

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text, task_type="RETRIEVAL_DOCUMENT") for text in texts]

    def embed_query(self, text: str) -> list[float]:
        cache_key = text.strip().lower()
        cached = self._query_cache.get(cache_key)
        if cached is not None:
            return cached
        vector = self._embed(text, task_type="RETRIEVAL_QUERY")
        if len(self._query_cache) >= 128:
            self._query_cache.pop(next(iter(self._query_cache)))
        self._query_cache[cache_key] = vector
        return vector

    def _embed(self, text: str, *, task_type: str) -> list[float]:
        from google.genai import types

        try:
            response = self._client.models.embed_content(
                model=self._model,
                contents=text,
                config=types.EmbedContentConfig(
                    task_type=task_type,
                    output_dimensionality=768,
                ),
            )
        except Exception as exc:
            logger.warning("Gemini embedding failed (%s): %s", self._model, exc)
            raise RuntimeError(
                "The embedding service is temporarily unavailable."
            ) from exc

        return _embedding_values(response)


def _normalize_embedding_model(model: str) -> str:
    cleaned = model.strip()
    if cleaned in {"text-embedding-004", "models/text-embedding-004"}:
        logger.warning(
            "text-embedding-004 is retired; using gemini-embedding-001 instead."
        )
        return "gemini-embedding-001"
    if cleaned.startswith("models/"):
        cleaned = cleaned.removeprefix("models/")
    return cleaned


def _embedding_values(response: object) -> list[float]:
    embeddings = getattr(response, "embeddings", None) or []
    if not embeddings:
        raise RuntimeError("Empty embedding response from Gemini.")
    first = embeddings[0]
    values = getattr(first, "values", None)
    if values is None and isinstance(first, dict):
        values = first.get("values")
    if not values:
        raise RuntimeError("Could not parse embedding vector from Gemini response.")
    return list(values)


def build_embedding_provider() -> EmbeddingProvider:
    mode = settings.assistant_rag_embedding_mode
    if mode == "auto":
        mode = "gemini" if settings.gemini_api_key else "hash"
    if mode == "gemini":
        if not settings.gemini_api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is required for Gemini embeddings. "
                "Use ASSISTANT_RAG_EMBEDDING_MODE=hash for offline ingest."
            )
        return GeminiEmbeddingProvider(
            settings.gemini_api_key,
            settings.assistant_embedding_model,
        )
    return HashEmbeddingProvider()

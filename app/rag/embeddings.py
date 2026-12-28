"""Ollama embedding client used by the RAG pipeline."""
import os
from collections.abc import Sequence

import httpx
from dotenv import load_dotenv

load_dotenv()

EMBEDDING_DIMENSIONS = 768


class OllamaEmbeddingClient:
    """Generate role-aware vectors using Ollama's /api/embed endpoint."""

    def __init__(
        self,
        model: str | None = None,
        base_url: str | None = None,
        timeout: float = 120.0,
    ) -> None:
        self.model = model or os.getenv(
            "OLLAMA_EMBEDDING_MODEL", "nomic-embed-text:v1.5"
        )
        self.base_url = (
            base_url or os.getenv(
                "OLLAMA_BASE_URL", "http://127.0.0.1:11434"
            )
        ).rstrip("/")
        self.timeout = timeout

    def _embed_many(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []
        if any(not text or not text.strip() for text in texts):
            raise ValueError("Texts must not contain empty values")

        response = httpx.post(
            f"{self.base_url}/api/embed",
            json={"model": self.model, "input": list(texts)},
            timeout=self.timeout,
        )
        response.raise_for_status()
        embeddings = response.json().get("embeddings")

        if not isinstance(embeddings, list) or len(embeddings) != len(texts):
            raise ValueError("Ollama returned an invalid embedding response")

        vectors = []
        for values in embeddings:
            vector = [float(value) for value in values]
            if len(vector) != EMBEDDING_DIMENSIONS:
                raise ValueError(
                    f"Expected {EMBEDDING_DIMENSIONS} embedding dimensions, "
                    f"received {len(vector)}. Check the embedding model and "
                    "the PostgreSQL vector column."
                )
            vectors.append(vector)
        return vectors

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        """Embed source chunks with Nomic's document-task prefix."""
        prefixed = [f"search_document: {text}" for text in texts]
        return self._embed_many(prefixed)

    def embed_query(self, query: str) -> list[float]:
        """Embed a user question with Nomic's query-task prefix."""
        if not query or not query.strip():
            raise ValueError("Query must not be empty")
        return self._embed_many([f"search_query: {query}"])[0]

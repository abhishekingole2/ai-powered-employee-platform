"""Ollama embedding client used by the RAG pipeline."""
import os
from collections.abc import Sequence

import httpx
from dotenv import load_dotenv

load_dotenv()

EMBEDDING_DIMENSIONS = 768


class OllamaEmbeddingClient:
    """Generate vectors from Ollama's /api/embed endpoint."""

    def __init__(
        self,
        model: str | None = None,
        base_url: str | None = None,
        timeout: float = 120.0,
    ) -> None:
        self.model = model or os.getenv(
            "OLLAMA_EMBEDDING_MODEL", "nomic-embed-text"
        )
        self.base_url = (
            base_url or os.getenv(
                "OLLAMA_BASE_URL", "http://127.0.0.1:11434"
            )
        ).rstrip("/")
        self.timeout = timeout

    def _validate_vector(self, values: list[float]) -> list[float]:
        vector = [float(value) for value in values]
        if len(vector) != EMBEDDING_DIMENSIONS:
            raise ValueError(
                f"Expected {EMBEDDING_DIMENSIONS} embedding dimensions, "
                f"received {len(vector)}. Check OLLAMA_EMBEDDING_MODEL "
                "and the database vector column."
            )
        return vector

    def embed(self, text: str) -> list[float]:
        """Generate one embedding vector."""
        return self.embed_many([text])[0]

    def embed_many(self, texts: Sequence[str]) -> list[list[float]]:
        """Generate a batch of embedding vectors in one Ollama request."""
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

        return [self._validate_vector(vector) for vector in embeddings]

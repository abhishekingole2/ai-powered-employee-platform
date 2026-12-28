"""Ollama embedding client used by the RAG pipeline."""
import os

import httpx
from dotenv import load_dotenv

load_dotenv()


class OllamaEmbeddingClient:
    """Generate embeddings from Ollama's /api/embed endpoint."""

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

    def embed(self, text: str) -> list[float]:
        """Generate a single vector and validate its dimension."""
        if not text or not text.strip():
            raise ValueError("Text must not be empty")

        response = httpx.post(
            f"{self.base_url}/api/embed",
            json={"model": self.model, "input": text},
            timeout=self.timeout,
        )
        response.raise_for_status()
        embeddings = response.json().get("embeddings")

        if not isinstance(embeddings, list) or not embeddings:
            raise ValueError("Ollama returned an invalid embedding response")

        vector = [float(value) for value in embeddings[0]]
        if len(vector) != 768:
            raise ValueError(
                f"Expected 768 embedding dimensions, received {len(vector)}. "
                "Check OLLAMA_EMBEDDING_MODEL and the database vector column."
            )
        return vector

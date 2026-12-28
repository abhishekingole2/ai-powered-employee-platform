from unittest.mock import Mock, patch

import pytest

from app.rag.embeddings import EMBEDDING_DIMENSIONS, OllamaEmbeddingClient


def test_embed_many_sends_batch_to_ollama():
    vectors = [[0.1] * EMBEDDING_DIMENSIONS, [0.2] * EMBEDDING_DIMENSIONS]
    response = Mock()
    response.json.return_value = {"embeddings": vectors}

    with patch("app.rag.embeddings.httpx.post", return_value=response) as post:
        client = OllamaEmbeddingClient(base_url="http://localhost:11434")
        result = client.embed_many(["leave policy", "holiday policy"])

    post.assert_called_once()
    assert post.call_args.kwargs["json"]["input"] == [
        "leave policy", "holiday policy"
    ]
    assert result == vectors


def test_embed_many_rejects_empty_text():
    client = OllamaEmbeddingClient()
    with pytest.raises(ValueError):
        client.embed_many(["valid text", "  "])


def test_embed_rejects_wrong_vector_dimension():
    response = Mock()
    response.json.return_value = {"embeddings": [[0.1, 0.2]]}

    with patch("app.rag.embeddings.httpx.post", return_value=response):
        client = OllamaEmbeddingClient()
        with pytest.raises(ValueError, match="Expected 768"):
            client.embed("hello")


def test_embed_many_returns_empty_list_for_empty_input():
    client = OllamaEmbeddingClient()
    assert client.embed_many([]) == []

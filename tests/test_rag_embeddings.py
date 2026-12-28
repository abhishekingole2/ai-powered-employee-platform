from unittest.mock import Mock, patch

import pytest

from app.rag.embeddings import EMBEDDING_DIMENSIONS, OllamaEmbeddingClient


def test_embed_documents_sends_document_prefix_and_batch():
    vectors = [[0.1] * EMBEDDING_DIMENSIONS, [0.2] * EMBEDDING_DIMENSIONS]
    response = Mock()
    response.json.return_value = {"embeddings": vectors}

    with patch("app.rag.embeddings.httpx.post", return_value=response) as post:
        client = OllamaEmbeddingClient(base_url="http://localhost:11434")
        result = client.embed_documents(["leave policy", "holiday policy"])

    post.assert_called_once()
    assert post.call_args.kwargs["json"]["input"] == [
        "search_document: leave policy",
        "search_document: holiday policy",
    ]
    assert result == vectors


def test_embed_query_sends_query_prefix():
    response = Mock()
    response.json.return_value = {"embeddings": [[0.3] * EMBEDDING_DIMENSIONS]}

    with patch("app.rag.embeddings.httpx.post", return_value=response) as post:
        client = OllamaEmbeddingClient()
        result = client.embed_query("How much annual leave do I get?")

    assert post.call_args.kwargs["json"]["input"] == [
        "search_query: How much annual leave do I get?"
    ]
    assert len(result) == EMBEDDING_DIMENSIONS


def test_embed_documents_rejects_empty_text():
    client = OllamaEmbeddingClient()
    with pytest.raises(ValueError):
        client.embed_documents(["valid text", "  "])


def test_embed_query_rejects_empty_text():
    client = OllamaEmbeddingClient()
    with pytest.raises(ValueError):
        client.embed_query("  ")


def test_embedding_client_rejects_wrong_vector_dimension():
    response = Mock()
    response.json.return_value = {"embeddings": [[0.1, 0.2]]}

    with patch("app.rag.embeddings.httpx.post", return_value=response):
        client = OllamaEmbeddingClient()
        with pytest.raises(ValueError, match="Expected 768"):
            client.embed_query("hello")

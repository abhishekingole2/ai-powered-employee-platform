"""SQLAlchemy models for the employee knowledge base."""
from datetime import datetime, timezone

from pgvector.sqlalchemy import Vector
from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.models import Base

# nomic-embed-text produces 768-dimensional vectors.
EMBEDDING_DIMENSIONS = 768


class KnowledgeDocumentDB(Base):
    """A document owned by the user who uploaded it."""

    __tablename__ = "knowledge_documents"

    id = Column(Integer, primary_key=True)
    owner_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    content_type = Column(String(120), nullable=True)
    status = Column(String(30), nullable=False, default="processing")
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    chunks = relationship(
        "KnowledgeChunkDB",
        back_populates="document",
        cascade="all, delete-orphan",
        order_by="KnowledgeChunkDB.chunk_index",
    )


class KnowledgeChunkDB(Base):
    """An extracted text chunk and its embedding."""

    __tablename__ = "knowledge_chunks"

    id = Column(Integer, primary_key=True)
    document_id = Column(
        Integer,
        ForeignKey("knowledge_documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    page_number = Column(Integer, nullable=True)
    chunk_metadata = Column(JSON, nullable=False, default=dict)
    embedding = Column(Vector(EMBEDDING_DIMENSIONS), nullable=False)

    document = relationship("KnowledgeDocumentDB", back_populates="chunks")

    __table_args__ = (
        Index(
            "ix_knowledge_chunks_embedding_cosine",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"},
            postgresql_with={"m": 16, "ef_construction": 64},
        ),
    )

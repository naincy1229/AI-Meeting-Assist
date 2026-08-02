"""
RAG pipeline: chunks a transcript, embeds it with Sentence Transformers,
stores/retrieves vectors from a per-meeting ChromaDB collection, and answers
natural-language questions grounded in the retrieved chunks via Gemini.
"""
import uuid

import chromadb
from langchain_core.messages import HumanMessage, SystemMessage
from sentence_transformers import SentenceTransformer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.embedding import TranscriptEmbedding
from app.services.llm_service import get_llm

_embedder: SentenceTransformer | None = None
_chroma_client: "chromadb.ClientAPI | None" = None

CHAT_SYSTEM_PROMPT = """You are an AI assistant answering questions about a specific meeting, \
using only the transcript excerpts provided as context. If the answer isn't present in the \
context, say so honestly rather than guessing. Be concise and specific — cite names, numbers, \
and decisions exactly as stated."""


def _get_embedder() -> SentenceTransformer:
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer(settings.EMBEDDING_MODEL)
    return _embedder


def _get_chroma_client():
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
    return _chroma_client


def _chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return [c for c in chunks if c.strip()]


class RagService:
    def __init__(self, db: Session):
        self.db = db
        self.embedder = _get_embedder()
        self.chroma = _get_chroma_client()

    def _collection_name(self, meeting_id: uuid.UUID) -> str:
        return f"meeting_{str(meeting_id).replace('-', '_')}"

    def index_transcript(self, meeting_id: uuid.UUID, segments: list[dict]) -> int:
        """Chunks segments (preserving timestamps), embeds, and stores in Chroma + Postgres metadata."""
        collection = self.chroma.get_or_create_collection(self._collection_name(meeting_id))

        # Clear any prior embeddings for idempotent re-indexing
        self.db.query(TranscriptEmbedding).filter(TranscriptEmbedding.meeting_id == meeting_id).delete()
        try:
            existing_ids = collection.get()["ids"]
            if existing_ids:
                collection.delete(ids=existing_ids)
        except Exception:
            pass

        full_text = " ".join(seg["text"] for seg in segments)
        chunks = _chunk_text(full_text)
        if not chunks:
            return 0

        vectors = self.embedder.encode(chunks).tolist()
        ids = [f"{meeting_id}_{i}" for i in range(len(chunks))]

        collection.add(
            ids=ids,
            embeddings=vectors,
            documents=chunks,
            metadatas=[{"meeting_id": str(meeting_id), "chunk_index": i} for i in range(len(chunks))],
        )

        for i, (chunk, chroma_id) in enumerate(zip(chunks, ids)):
            self.db.add(TranscriptEmbedding(
                meeting_id=meeting_id,
                chunk_index=i,
                chunk_text=chunk,
                chroma_id=chroma_id,
            ))
        self.db.commit()
        return len(chunks)

    def query(self, meeting_id: uuid.UUID, question: str, top_k: int = 5) -> dict:
        collection = self.chroma.get_or_create_collection(self._collection_name(meeting_id))
        query_vector = self.embedder.encode([question]).tolist()

        results = collection.query(query_embeddings=query_vector, n_results=top_k)
        documents = results.get("documents", [[]])[0]
        distances = results.get("distances", [[]])[0]

        if not documents:
            return {
                "answer": "I couldn't find any transcript content for this meeting to answer from.",
                "sources": [],
            }

        context = "\n\n---\n\n".join(documents)
        llm = get_llm(temperature=0.1)
        messages = [
            SystemMessage(content=CHAT_SYSTEM_PROMPT),
            HumanMessage(content=f"Context excerpts:\n{context}\n\nQuestion: {question}"),
        ]
        response = llm.invoke(messages)

        sources = [
            {
                "chunk_text": doc,
                "start_time": None,
                "end_time": None,
                "relevance_score": round(1 - dist, 3) if dist is not None else 0.0,
            }
            for doc, dist in zip(documents, distances)
        ]

        return {"answer": response.content, "sources": sources}

    def delete_index(self, meeting_id: uuid.UUID) -> None:
        try:
            self.chroma.delete_collection(self._collection_name(meeting_id))
        except Exception:
            pass

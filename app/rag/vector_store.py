"""Step 3 of RAG: store the vectors and find the ones closest to a question."""
from functools import lru_cache

import numpy as np

from app.rag.embeddings import get_embedder
from app.rag.loader import load_chunks


class VectorStore:
    def __init__(self, embedder):
        self.embedder = embedder
        self.chunks: list[dict] = []
        self.matrix: np.ndarray | None = None

    def build(self, chunks: list[dict]) -> None:
        self.chunks = chunks
        self.matrix = self.embedder.embed([c["text"] for c in chunks])  # (num_chunks, dim)

    def search(self, query: str, k: int = 3) -> list[dict]:
        """Cosine similarity. Vectors are already length 1, so it is just a dot product."""
        query_vector = self.embedder.embed([query])[0]
        scores = self.matrix @ query_vector
        best = np.argsort(-scores)[:k]
        return [{**self.chunks[i], "score": float(scores[i])} for i in best]


@lru_cache(maxsize=1)
def get_vector_store() -> VectorStore:
    """Built once per process (the knowledge base is small, so this takes a few seconds)."""
    store = VectorStore(get_embedder())
    store.build(load_chunks())
    return store

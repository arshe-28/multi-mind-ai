import faiss
import numpy as np


class VectorStore:

    def __init__(self, dimension: int = 384):
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)
        self.chunks = []

    def add_chunks(self, chunks: list[dict], embeddings: list[list[float]]):

        vectors = np.array(embeddings, dtype="float32")

        if vectors.ndim != 2 or vectors.shape[1] != self.dimension:
            raise ValueError("Embedding dimensions do not match the FAISS index.")

        if len(chunks) != len(vectors):
            raise ValueError("Number of chunks and embeddings must match.")

        self.index.add(vectors)
        self.chunks.extend(chunks)

    def search(self, query_embedding: list[float], top_k: int = 5):

        if not self.chunks:
            return []

        query_vector = np.array(
            [query_embedding],
            dtype="float32"
        )

        if query_vector.shape[1] != self.dimension:
            raise ValueError("Query embedding dimension does not match the index.")

        scores, indices = self.index.search(
            query_vector,
            min(top_k, len(self.chunks))
        )

        results = []

        for score, index in zip(scores[0], indices[0]):

            if index == -1:
                continue

            results.append({
                **self.chunks[index],
                "similarity_score": float(score)
            })

        return results

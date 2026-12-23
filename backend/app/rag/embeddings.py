from sentence_transformers import SentenceTransformer

_MODEL = None

class EmbeddingService:

    def __init__(self):
        global _MODEL
        if _MODEL is None:
            _MODEL = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        self.model = _MODEL

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embeddings.tolist()

    def embed_query(self, query: str) -> list[float]:
        embedding = self.model.encode(
            query,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embedding.tolist()

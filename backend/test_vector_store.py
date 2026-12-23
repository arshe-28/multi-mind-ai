from app.rag.embeddings import EmbeddingService
from app.rag.vector_store import VectorStore

service = EmbeddingService()

chunks = [
    {
        "chunk_id": "chunk_001",
        "doc_name": "rag_guide.pdf",
        "page_number": 1,
        "text": "Retrieval augmented generation combines language models with external knowledge sources."
    },
    {
        "chunk_id": "chunk_002",
        "doc_name": "rag_guide.pdf",
        "page_number": 2,
        "text": "Vector databases store embeddings and retrieve semantically similar information."
    },
    {
        "chunk_id": "chunk_003",
        "doc_name": "python_guide.pdf",
        "page_number": 1,
        "text": "Python is a popular programming language used for software development."
    }
]

texts = [chunk["text"] for chunk in chunks]

embeddings = service.embed_documents(texts)

store = VectorStore(dimension=384)

store.add_chunks(chunks, embeddings)

query = "How does RAG retrieve external knowledge?"

query_embedding = service.embed_query(query)

results = store.search(query_embedding, top_k=2)

print("\nFAISS test successful!")
print("Total vectors stored:", store.index.ntotal)

print("\nSearch results:")

for result in results:
    print("\nDocument:", result["doc_name"])
    print("Page:", result["page_number"])
    print("Similarity:", round(result["similarity_score"], 4))
    print("Text:", result["text"])


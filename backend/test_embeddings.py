from app.rag.embeddings import EmbeddingService

service = EmbeddingService()

documents = [
    "Retrieval augmented generation uses external documents to provide context.",
    "Vector databases store numerical representations of text.",
    "Python is a programming language."
]

document_embeddings = service.embed_documents(documents)

query = "How does RAG use external information?"
query_embedding = service.embed_query(query)

print("Embedding test successful!")
print("Number of document embeddings:", len(document_embeddings))
print("Document vector dimensions:", len(document_embeddings[0]))
print("Query vector dimensions:", len(query_embedding))
print("First 5 vector values:", document_embeddings[0][:5])

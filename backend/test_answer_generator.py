from app.rag.embeddings import EmbeddingService
from app.rag.vector_store import VectorStore
from app.rag.answer_generator import generate_answer

service = EmbeddingService()

chunks = [
    {
        "chunk_id": "chunk_001",
        "doc_name": "rag_guide.pdf",
        "page_number": 1,
        "text": "Retrieval augmented generation (RAG) combines large language models with external knowledge sources. It retrieves relevant information before generating an answer."
    },
    {
        "chunk_id": "chunk_002",
        "doc_name": "rag_guide.pdf",
        "page_number": 2,
        "text": "Vector databases store numerical representations called embeddings. These embeddings help retrieve semantically similar information."
    },
    {
        "chunk_id": "chunk_003",
        "doc_name": "python_guide.pdf",
        "page_number": 1,
        "text": "Python is a popular programming language used for software development, automation, and data analysis."
    }
]

texts = [chunk["text"] for chunk in chunks]

embeddings = service.embed_documents(texts)

store = VectorStore(dimension=384)
store.add_chunks(chunks, embeddings)

question = "What is retrieval augmented generation and how does it work?"

query_embedding = service.embed_query(question)

retrieved_chunks = store.search(query_embedding, top_k=2)

print("\nRetrieved chunks:", len(retrieved_chunks))

answer = generate_answer(question, retrieved_chunks)

print("\nGENERATED ANSWER:\n")
print(answer)

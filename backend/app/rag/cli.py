import argparse
import uuid

from app.rag.ingestion import extract_pdf_pages
from app.rag.chunking import create_chunks
from app.rag.embeddings import EmbeddingService
from app.rag.vector_store import VectorStore
from app.rag.answer_generator import generate_answer


def build_document_index(pdf_path: str):

    session_id = str(uuid.uuid4())

    print("\n[1/4] Extracting PDF text...")

    pages = extract_pdf_pages(
        pdf_path=pdf_path,
        session_id=session_id
    )

    if not pages:
        raise ValueError("No readable text found in the PDF.")

    print(f"Extracted {len(pages)} pages.")

    print("\n[2/4] Creating document chunks...")

    chunks = create_chunks(
        extracted_pages=pages,
        chunk_size=500,
        chunk_overlap=100
    )

    if not chunks:
        raise ValueError("No document chunks were created.")

    print(f"Created {len(chunks)} chunks.")

    print("\n[3/4] Generating embeddings...")

    embedding_service = EmbeddingService()

    embeddings = embedding_service.embed_documents(
        [chunk["text"] for chunk in chunks]
    )

    print(f"Generated {len(embeddings)} embeddings.")

    print("\n[4/4] Building FAISS vector index...")

    vector_store = VectorStore()

    vector_store.add_chunks(
        chunks=chunks,
        embeddings=embeddings
    )

    print(f"Indexed {len(chunks)} chunks successfully.")

    return embedding_service, vector_store


def run_cli(pdf_path: str):

    print("=" * 55)
    print("       MULTI-MIND DOCUMENT Q&A CLI")
    print("=" * 55)

    embedding_service, vector_store = build_document_index(pdf_path)

    print("\nDocument is ready for questions.")
    print("Type 'exit' or 'quit' to close the application.")

    while True:

        question = input("\nYour question: ").strip()

        if question.lower() in ["exit", "quit"]:
            print("\nExiting MULTI-MIND CLI.")
            break

        if not question:
            print("Please enter a question.")
            continue

        print("\nRetrieving relevant document evidence...")

        query_embedding = embedding_service.embed_query(question)

        retrieved_chunks = vector_store.search(
            query_embedding=query_embedding,
            top_k=5
        )

        print(f"Retrieved {len(retrieved_chunks)} relevant chunks.")

        print("\nGenerating answer...")

        answer = generate_answer(
            question=question,
            retrieved_chunks=retrieved_chunks
        )

        print("\n" + "=" * 55)
        print("ANSWER")
        print("=" * 55)

        print(answer)

        print("\n" + "-" * 55)
        print("SOURCE REFERENCES")
        print("-" * 55)

        if retrieved_chunks:
            for index, chunk in enumerate(retrieved_chunks, start=1):
                print(
                    f"[S{index}] "
                    f"Document: {chunk['doc_name']} | "
                    f"Page: {chunk['page_number']}"
                )
        else:
            print("No document sources were retrieved.")

        print("=" * 55)


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="MULTI-MIND Document Q&A CLI"
    )

    parser.add_argument(
        "--pdf",
        required=True,
        help="Path to the PDF document"
    )

    args = parser.parse_args()

    try:
        run_cli(args.pdf)

    except Exception as error:
        print(f"\nCLI Error: {error}")
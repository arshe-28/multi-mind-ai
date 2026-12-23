from app.rag.ingestion import extract_pdf_pages
from app.rag.chunking import create_chunks

PDF_PATH = "backend/sample_docs/RAG_Easy_Guide_for_Beginners.pdf"

pages = extract_pdf_pages(
    pdf_path=PDF_PATH,
    session_id="test_session_001"
)

chunks = create_chunks(
    extracted_pages=pages,
    chunk_size=500,
    chunk_overlap=100
)

print(f"\nTotal pages extracted: {len(pages)}")
print(f"Total chunks created: {len(chunks)}")

for index, chunk in enumerate(chunks[:5], start=1):
    print(f"\nChunk {index}")
    print(f"Chunk ID: {chunk['chunk_id']}")
    print(f"Document: {chunk['doc_name']}")
    print(f"Page: {chunk['page_number']}")
    print(f"Characters: {len(chunk['text'])}")
    print(f"Text preview: {chunk['text'][:150]}")
    print("-" * 50)

print("\nChunking test completed.")

from app.rag.ingestion import extract_pdf_pages

PDF_PATH = "backend/sample_docs/RAG_Easy_Guide_for_Beginners.pdf"

pages = extract_pdf_pages(
    pdf_path=PDF_PATH,
    session_id="test_session_001"
)

print(f"\nTotal extracted pages: {len(pages)}")

for page in pages:
    print(f"\nDocument: {page['doc_name']}")
    print(f"Page: {page['page_number']}")
    print(f"Text preview: {page['text'][:300]}")
    print("-" * 50)

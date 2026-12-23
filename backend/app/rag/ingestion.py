from pathlib import Path
import pymupdf


def extract_pdf_pages(pdf_path: str, session_id: str) -> list[dict]:
    file_path = Path(pdf_path)

    if not file_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if file_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    extracted_pages = []

    with pymupdf.open(file_path) as document:
        for page_number, page in enumerate(document, start=1):
            text = page.get_text("text").strip()

            if not text:
                continue

            extracted_pages.append({
                "session_id": session_id,
                "doc_name": file_path.name,
                "page_number": page_number,
                "text": text
            })

    return extracted_pages


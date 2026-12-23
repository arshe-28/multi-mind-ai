from uuid import uuid4


def create_chunks(
    extracted_pages: list[dict],
    chunk_size: int = 500,
    chunk_overlap: int = 100
) -> list[dict]:

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    chunks = []
    step = chunk_size - chunk_overlap

    for page in extracted_pages:
        text = page["text"]

        for start in range(0, len(text), step):
            chunk_text = text[start:start + chunk_size]

            if not chunk_text.strip():
                continue

            chunks.append({
                "chunk_id": str(uuid4()),
                "session_id": page["session_id"],
                "doc_name": page["doc_name"],
                "page_number": page["page_number"],
                "text": chunk_text
            })

    return chunks

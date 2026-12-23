from typing import Any


def build_shared_evidence_pool(
    retrieved_chunks: list[dict[str, Any]]
) -> dict[str, Any]:

    evidence = []
    seen_chunks = set()

    for chunk in retrieved_chunks:

        chunk_id = chunk.get("chunk_id")

        if chunk_id in seen_chunks:
            continue

        seen_chunks.add(chunk_id)

        source_id = f"S{len(evidence) + 1}"

        evidence.append({
            "source_id": source_id,
            "chunk_id": chunk_id,
            "doc_name": chunk["doc_name"],
            "page_number": chunk["page_number"],
            "text": chunk["text"],
            "similarity_score": chunk.get("similarity_score")
        })

    return {
        "documents": evidence,
        "retrieval_metadata": {
            "total_chunks_retrieved": len(retrieved_chunks),
            "unique_chunks": len(evidence)
        }
    }

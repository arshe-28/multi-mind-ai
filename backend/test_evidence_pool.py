from app.rag.evidence_pool import build_shared_evidence_pool


def test_build_shared_evidence_pool():

    retrieved_chunks = [
        {
            "chunk_id": "chunk-1",
            "doc_name": "proposal.pdf",
            "page_number": 1,
            "text": "First evidence.",
            "similarity_score": 0.92
        },
        {
            "chunk_id": "chunk-2",
            "doc_name": "proposal.pdf",
            "page_number": 2,
            "text": "Second evidence.",
            "similarity_score": 0.85
        },
        {
            "chunk_id": "chunk-1",
            "doc_name": "proposal.pdf",
            "page_number": 1,
            "text": "First evidence.",
            "similarity_score": 0.92
        }
    ]

    result = build_shared_evidence_pool(retrieved_chunks)

    assert len(result["documents"]) == 2
    assert result["documents"][0]["source_id"] == "S1"
    assert result["documents"][1]["source_id"] == "S2"
    assert result["retrieval_metadata"]["total_chunks_retrieved"] == 3
    assert result["retrieval_metadata"]["unique_chunks"] == 2

    print("Evidence pool test passed.")
    print(result)


if __name__ == "__main__":
    test_build_shared_evidence_pool()

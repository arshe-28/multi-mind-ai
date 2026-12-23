import pytest

from app.orchestration.evidence_check import build_evidence_context


@pytest.fixture
def sample_data():
    return (
        "I want to start an AI automation agency.",
        {"budget": "Limited", "experience": "Beginner"},
        {"growth_strategist": {"summary": "Focus on small businesses."}},
        {"growth_strategist": {"remaining_uncertainties": ["Customer demand"]}},
    )


def test_build_evidence_context_preserves_all_inputs(sample_data):
    original_input, context, analyses, discussions = sample_data
    document = {
        "source_id": "S1",
        "doc_name": "plan.pdf",
        "page_number": 1,
        "text": "Evidence text",
    }
    shared_evidence = {
        "documents": [document],
        "retrieval_metadata": {"unique_chunks": 1},
    }

    result = build_evidence_context(
        original_input, context, analyses, discussions, shared_evidence
    )

    assert result["user_provided_information"]["original_input"] == original_input
    assert result["user_provided_information"]["additional_context"] == context
    assert result["document_evidence"] == [document]
    assert result["retrieval_metadata"]["unique_chunks"] == 1
    assert result["agent_contributions"] == analyses
    assert result["discussion_contributions"] == discussions


def test_verification_status_is_explicit(sample_data):
    result = build_evidence_context(*sample_data)
    assert "Not externally verified" in result["verification_status"]


@pytest.mark.parametrize(
    "args",
    [
        ("", {}, {}, {}),
        ("Test idea", "invalid context", {}, {}),
        ("Test idea", {}, [], {}),
        ("Test idea", {}, {}, []),
    ],
)
def test_rejects_invalid_inputs(args):
    with pytest.raises(ValueError):
        build_evidence_context(*args)


def test_rejects_non_list_document_evidence(sample_data):
    with pytest.raises(ValueError, match="must be a list"):
        build_evidence_context(*sample_data, {"documents": "not-a-list"})


def test_rejects_non_dict_document_items(sample_data):
    with pytest.raises(ValueError, match="Each document"):
        build_evidence_context(*sample_data, {"documents": ["not-a-dict"]})

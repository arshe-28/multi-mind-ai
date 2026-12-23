"""Build a structured evidence context for final synthesis."""
from typing import Any


def build_evidence_context(
    original_input: str,
    context: dict[str, Any],
    analyses: dict[str, Any],
    discussions: dict[str, Any],
    shared_evidence: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if not isinstance(original_input, str) or not original_input.strip():
        raise ValueError("Original input cannot be empty.")
    if not isinstance(context, dict):
        raise ValueError("Context must be a dictionary.")
    if not isinstance(analyses, dict):
        raise ValueError("Agent analyses must be a dictionary.")
    if not isinstance(discussions, dict):
        raise ValueError("Agent discussions must be a dictionary.")
    if shared_evidence is not None and not isinstance(shared_evidence, dict):
        raise ValueError("Shared evidence must be a dictionary.")

    shared_evidence = shared_evidence or {}
    documents = shared_evidence.get("documents", [])
    if not isinstance(documents, list):
        raise ValueError("Document evidence must be a list.")
    if any(not isinstance(document, dict) for document in documents):
        raise ValueError("Each document evidence item must be a dictionary.")

    return {
        "user_provided_information": {
            "original_input": original_input.strip(),
            "additional_context": context,
        },
        "document_evidence": documents,
        "retrieval_metadata": shared_evidence.get("retrieval_metadata", {}),
        "agent_contributions": analyses,
        "discussion_contributions": discussions,
        "verification_status": (
            "Not externally verified: document evidence is provided for "
            "grounding, but claims have not been independently checked "
            "against external sources."
        ),
    }

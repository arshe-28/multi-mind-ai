from app.services.llm_service import client
from app.services.model_config import SUPER_MODEL
from app.services.token_config import RAG_ANSWER_MAX_TOKENS


def generate_answer(question: str, retrieved_chunks: list[dict]) -> str:

    if not retrieved_chunks:
        return "I could not find relevant information in the uploaded documents."

    context_parts = []

    for index, chunk in enumerate(retrieved_chunks, start=1):
        source_id = f"S{index}"

        context_parts.append(
            f"[{source_id}]\n"
            f"Document: {chunk['doc_name']}\n"
            f"Page: {chunk['page_number']}\n"
            f"Content:\n{chunk['text']}\n"
        )

    context = "\n".join(context_parts)

    prompt = f"""
You are a document-grounded question-answering assistant.

Answer the user's question using only the provided document evidence.

Rules:
1. Answer conversationally and concisely, usually in 2–4 short sentences (about 60–100 words).
2. Give a complete answer; do not add headings or lists unless the question requires them.
3. Use only the provided document evidence. Do not invent facts.
4. If the documents do not contain the answer, say so briefly.
5. Cite factual claims with source IDs such as [S1]. The interface groups citations at the end.

DOCUMENT EVIDENCE:
{context}

USER QUESTION:
{question}

Provide one concise, complete conversational answer. Do not exceed what is needed to answer the question.
"""

    response = client.chat.completions.create(
        model=SUPER_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=RAG_ANSWER_MAX_TOKENS
    )

    return response.choices[0].message.content

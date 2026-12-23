import hashlib
import json
import logging
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from app.orchestration.discussion import run_multi_agent_discussion
from app.services.safety import screen_user_input
from app.services.memory_store import (init_db, ensure_conversation, add_message, get_history,
    save_document, get_document_chunks, list_conversations, get_documents)
from app.rag.ingestion import extract_pdf_pages
from app.rag.chunking import create_chunks
from app.rag.embeddings import EmbeddingService
from app.rag.vector_store import VectorStore
from app.rag.evidence_pool import build_shared_evidence_pool

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
app = FastAPI(title="MULTI-MIND API", description="Document-Grounded Collaborative AI Decision Engine", version="1.4.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_FILES = 5
# Retrieve a small, relevant set from every uploaded document instead of
# allowing one document to occupy the entire global top-k result.
TOP_K_PER_DOCUMENT = 2
UPLOAD_DIR = Path(__file__).resolve().parents[1] / "uploads"

@app.on_event("startup")
def startup():
    init_db()

class DecisionRequest(BaseModel):
    original_input: str = Field(..., min_length=1)
    context: dict = Field(default_factory=dict)
    conversation_id: str | None = None
    @field_validator("original_input")
    @classmethod
    def validate_original_input(cls, value: str):
        if not value.strip():
            raise ValueError("Decision input cannot be empty.")
        return value.strip()


def valid_conversation_id(value: str | None) -> str:
    if not value:
        return str(uuid.uuid4())
    try:
        return str(uuid.UUID(value))
    except (ValueError, TypeError, AttributeError):
        raise HTTPException(status_code=400, detail="Invalid conversation ID.")


def retrieve_session_evidence(conversation_id: str, query: str):
    """Retrieve relevant evidence per document so one PDF cannot crowd out others."""
    stored = get_document_chunks(conversation_id)
    if not stored:
        return None

    # Group persisted chunks by their source document. Each document gets its
    # own similarity search and therefore its own retrieval allowance.
    documents: dict[str, list[tuple[dict, list[float]]]] = {}
    for chunk, embedding in stored:
        doc_name = chunk.get("doc_name") or "Unknown document"
        documents.setdefault(doc_name, []).append((chunk, embedding))

    service = EmbeddingService()
    query_embedding = service.embed_query(query)
    retrieved = []

    for doc_name, document_items in documents.items():
        document_chunks = [item[0] for item in document_items]
        document_embeddings = [item[1] for item in document_items]
        store = VectorStore(dimension=len(document_embeddings[0]))
        store.add_chunks(document_chunks, document_embeddings)
        document_results = store.search(
            query_embedding,
            top_k=TOP_K_PER_DOCUMENT,
        )
        retrieved.extend(document_results)

    # Keep the strongest evidence first while retaining coverage from each
    # document. With the current five-PDF upload limit, this returns at most 10
    # chunks to the shared evidence pool.
    retrieved.sort(
        key=lambda item: item.get("similarity_score", 0.0),
        reverse=True,
    )

    if not retrieved:
        return None

    represented_documents = sorted({
        item.get("doc_name", "Unknown document") for item in retrieved
    })
    logger.info(
        "Document-aware retrieval: %d/%d documents represented, %d chunks selected",
        len(represented_documents),
        len(documents),
        len(retrieved),
    )
    return build_shared_evidence_pool(retrieved)


@app.get("/")
async def root():
    return {"message": "MULTI-MIND API is running", "status": "active", "version": app.version}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "MULTI-MIND API"}

@app.get("/api/conversations")
async def conversations():
    return {"conversations": list_conversations()}

@app.get("/api/conversations/{conversation_id}")
async def conversation_detail(conversation_id: str):
    conversation_id = valid_conversation_id(conversation_id)
    return {"conversation_id": conversation_id, "messages": get_history(conversation_id, limit=500), "documents": get_documents(conversation_id)}

@app.delete("/api/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    conversation_id = valid_conversation_id(conversation_id)
    from app.services.memory_store import connect
    with connect() as db:
        db.execute("DELETE FROM conversations WHERE id=?", (conversation_id,))
    return {"status": "deleted", "conversation_id": conversation_id}

@app.post("/api/decision")
async def create_decision(request: DecisionRequest):
    refusal = screen_user_input(request.original_input)
    if refusal:
        return {"status": "blocked", "final_synthesis": {"conclusion": refusal, "key_considerations": [], "recommendation": "", "next_steps": [], "confidence": "high"}}
    conversation_id = valid_conversation_id(request.conversation_id)
    try:
        ensure_conversation(conversation_id)
        history = get_history(conversation_id)
        context = dict(request.context)
        if history:
            context["conversation_history"] = history[-10:]
        evidence = retrieve_session_evidence(conversation_id, request.original_input)
        result = await run_multi_agent_discussion(request.original_input, context, shared_evidence=evidence)
        add_message(conversation_id, "user", request.original_input)
        answer = (result.get("final_synthesis") or {}).get("conclusion", "")
        if answer:
            add_message(conversation_id, "assistant", answer)
        result["conversation_id"] = conversation_id
        result["document"] = {"filenames": [d["filename"] for d in get_documents(conversation_id)]} if evidence else None
        return result
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        logger.exception("Decision workflow failed")
        raise HTTPException(status_code=500, detail="An internal error occurred while processing the decision. Please try again.")

@app.post("/api/decision/with-document")
async def create_document_grounded_decision(
    original_input: str = Form(...), context: str = Form("{}"), conversation_id: str = Form(None),
    files: list[UploadFile] | None = File(None), file: UploadFile | None = File(None),
):
    conversation_id = valid_conversation_id(conversation_id)
    if not original_input or not original_input.strip():
        raise HTTPException(status_code=400, detail="Decision input cannot be empty.")
    original_input = original_input.strip()
    refusal = screen_user_input(original_input)
    if refusal:
        return {"status": "blocked", "conversation_id": conversation_id, "final_synthesis": {"conclusion": refusal, "key_considerations": [], "recommendation": "", "next_steps": [], "confidence": "high"}}
    try:
        parsed_context = json.loads(context)
        if not isinstance(parsed_context, dict):
            raise HTTPException(status_code=400, detail="Context must be a JSON object.")
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Context must contain valid JSON.")
    incoming = files or ([file] if file else [])
    incoming = [item for item in incoming if item is not None]
    if len(incoming) > MAX_FILES:
        raise HTTPException(status_code=413, detail=f"A maximum of {MAX_FILES} PDFs can be uploaded at once.")
    ensure_conversation(conversation_id)
    filenames = []
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    try:
        for uploaded in incoming:
            filename = Path((uploaded.filename or "document.pdf").replace("\\", "/")).name
            if not filename.lower().endswith(".pdf"):
                raise HTTPException(status_code=400, detail="Only PDF files are supported.")
            content = await uploaded.read(MAX_FILE_SIZE + 1)
            if not content:
                raise HTTPException(status_code=400, detail=f"{filename} is empty.")
            if len(content) > MAX_FILE_SIZE:
                raise HTTPException(status_code=413, detail=f"{filename} exceeds the 10 MB limit.")
            digest = hashlib.sha256(content).hexdigest()
            stored_path = UPLOAD_DIR / f"{digest}.pdf"
            if not stored_path.exists():
                stored_path.write_bytes(content)
            pages = extract_pdf_pages(str(stored_path), session_id=conversation_id)
            if not pages:
                raise HTTPException(status_code=400, detail=f"No readable text found in {filename}. Scanned PDFs may require OCR.")
            for page in pages:
                page["doc_name"] = filename
            chunks = create_chunks(pages, chunk_size=500, chunk_overlap=100)
            if not chunks:
                raise HTTPException(status_code=400, detail=f"No usable text chunks were created from {filename}.")
            embedder = EmbeddingService()
            vectors = embedder.embed_documents([chunk["text"] for chunk in chunks])
            save_document(conversation_id, digest, filename, str(stored_path), chunks, vectors)
            filenames.append(filename)
        history = get_history(conversation_id)
        if history:
            parsed_context["conversation_history"] = history[-10:]
        evidence = retrieve_session_evidence(conversation_id, original_input)
        result = await run_multi_agent_discussion(original_input, parsed_context, shared_evidence=evidence)
        add_message(conversation_id, "user", original_input)
        answer = (result.get("final_synthesis") or {}).get("conclusion", "")
        if answer:
            add_message(conversation_id, "assistant", answer)
        result["conversation_id"] = conversation_id
        result["document"] = {"filenames": [d["filename"] for d in get_documents(conversation_id)], "uploaded_now": filenames}
        return result
    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        logger.exception("Document-grounded workflow failed")
        raise HTTPException(status_code=500, detail="An internal error occurred while processing the documents. Please try again.")
    finally:
        for uploaded in incoming:
            await uploaded.close()

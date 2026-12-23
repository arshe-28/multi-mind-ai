# MULTI-MIND
### The Collaborative AI Decision Engine

MULTI-MIND is an AI-powered decision-support application that brings together four specialised AI perspectives to examine ideas, problems and decisions. Its assistant, **Mascot**, provides a conversational interface and can coordinate the multi-agent workflow when deeper analysis is needed.

**Four perspectives. One controlled discussion. One balanced conclusion. The user makes the decision.**

## Core capabilities

- **Conversational assistant (Mascot):** Handles greetings and ordinary questions without invoking the specialist-agent workflow.
- **Multi-agent decision analysis:** Four specialised agents independently analyse a decision, take part in one controlled discussion round, and contribute to a final synthesis.
- **Document-grounded analysis:** Upload PDF documents and ask questions or request analysis based on their contents.
- **Multi-document retrieval:** Retrieves relevant chunks from each document in the conversation so one PDF does not crowd out all the others.
- **Clickable source references:** Document evidence is associated with source IDs, filenames and page numbers for citation in the response.
- **Conversation-level persistence:** Stores conversation messages, uploaded document metadata, chunks and embeddings in SQLite.
- **Conversation management:** Supports listing, retrieving and deleting conversations.

## The four agents

| Agent | Responsibility |
|---|---|
| Curious Contrarian | Questions assumptions and explores alternatives |
| Growth Strategist | Identifies opportunities and growth possibilities |
| Risk Analyst | Evaluates risks and uncertainties |
| Operator | Examines feasibility and execution |

The agents use the same underlying model with different role-specific prompts. Their perspectives are specialised by instructions; they are not separate independently trained models.

## How it works

### Decision workflow

1. The user submits an idea, problem or decision through the React frontend.
2. FastAPI validates the request and applies input safety checks.
3. The Discussion Manager starts the four specialist agents.
4. Agents independently analyse the input in parallel.
5. The agents participate in one controlled discussion round.
6. The evidence/context check organises relevant information, assumptions, disagreements and unknowns.
7. The synthesis model produces the final response.
8. The result is returned to the frontend.

At least three successful agent analyses are required for the discussion workflow to continue.

### Document workflow

1. The user uploads one or more PDFs in a conversation.
2. The backend extracts readable page text using PyMuPDF.
3. Text is split into overlapping chunks (500 characters with 100-character overlap in the current implementation).
4. The embedding model converts chunks into vectors.
5. Document metadata, chunks and embeddings are stored in SQLite for that conversation.
6. At query time, the backend searches each document separately and selects up to two relevant chunks per document.
7. Retrieved evidence is passed into the multi-agent workflow and final synthesis.
8. The response can cite the source document and page.

The current upload limits are **5 PDFs per request** and **10 MB per PDF**. PDFs without extractable text (for example, scanned PDFs without an OCR text layer) are rejected with an explanatory error.

## AI models and retrieval

**Agent and synthesis model:** `deepseek-flash`  
**API provider:** DeepSeek API (`https://api.deepseek.com`)

The current configuration uses the same model identifier for the specialist agents and final synthesis. Role-specific prompts distinguish the four agent perspectives.

**Embedding model:** `sentence-transformers/all-MiniLM-L6-v2`  
**Vector search:** FAISS using inner-product similarity with normalised embeddings.

## Technology stack

### Frontend
- React 19
- Vite 6
- JavaScript
- Axios

### Backend
- Python
- FastAPI
- Pydantic
- OpenAI-compatible Python client
- DeepSeek API
- SQLite
- PyMuPDF
- Sentence Transformers
- FAISS
- NumPy
- python-multipart

### Development and testing
- Git and GitHub
- pytest

## Project structure

```text
multi-mind/
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   │   └── mascot/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── .env.example
│   ├── package.json
│   └── vite.config.js
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── contrarian.py
│   │   │   ├── growth.py
│   │   │   ├── risk.py
│   │   │   └── operator.py
│   │   ├── orchestration/
│   │   │   ├── discussion.py
│   │   │   ├── evidence_check.py
│   │   │   └── synthesizer.py
│   │   ├── rag/
│   │   │   ├── chunking.py
│   │   │   ├── embeddings.py
│   │   │   ├── evidence_pool.py
│   │   │   ├── ingestion.py
│   │   │   └── vector_store.py
│   │   ├── services/
│   │   │   ├── conversation.py
│   │   │   ├── conversation_router.py
│   │   │   ├── llm_service.py
│   │   │   ├── memory_store.py
│   │   │   ├── model_config.py
│   │   │   ├── safety.py
│   │   │   └── token_config.py
│   │   └── main.py
│   ├── data/
│   ├── uploads/
│   ├── sample_docs/
│   ├── requirements.txt
│   └── test_*.py
│
└── README.md
```

Runtime data is stored separately from source code:
- SQLite database: `backend/data/multi_mind.db` by default.
- Uploaded PDF files: `backend/uploads/` by default.

These locations should be excluded from version control when they contain personal or user-provided data.

## Getting started

### Prerequisites

- Python 3.10 or later
- Node.js and npm
- A DeepSeek API key

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd multi-mind
```

### 2. Configure the backend

Open a terminal in the backend directory:

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment.

**Windows PowerShell:**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the backend directory and add:

```env
DEEPSEEK_API_KEY=your_deepseek_api_key
```

Do not commit `.env` or share your API key.

Start the backend:

```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

The API will be available at `http://127.0.0.1:8001`. Interactive API documentation is available at `http://127.0.0.1:8001/docs`.

### 3. Configure the frontend

Open a second terminal:

```bash
cd frontend
npm install
```

Create or update the frontend `.env` file:

```env
VITE_API_BASE_URL=http://127.0.0.1:8001
```

Start the frontend:

```bash
npm run dev
```

Vite normally serves the application at `http://localhost:5173`.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | API status and version |
| `GET` | `/health` | Health check |
| `GET` | `/api/conversations` | List conversations |
| `GET` | `/api/conversations/{conversation_id}` | Retrieve messages and document metadata for a conversation |
| `DELETE` | `/api/conversations/{conversation_id}` | Delete a conversation and its related database records |
| `POST` | `/api/decision` | Submit a decision or question to the decision workflow |
| `POST` | `/api/decision/with-document` | Submit a question with PDF upload and document-grounded analysis |

The document endpoint accepts multipart form data, including `original_input`, optional JSON `context`, optional `conversation_id`, and PDF file(s).

## Conversation and document memory

MULTI-MIND uses SQLite to persist:
- Conversation records and timestamps
- User and assistant messages
- Uploaded document metadata
- Extracted document chunks and their embeddings

Documents are associated with a conversation ID. Follow-up requests using the same conversation ID can retrieve that conversation's stored document chunks. A new conversation ID starts a separate context.

The frontend uses a conversation ID when communicating with the backend. Clearing browser data or using a different browser may mean the frontend no longer has the previous conversation ID, even though its records may remain in the backend database.

## Testing

The backend contains focused tests for agent prompts, orchestration, evidence handling, PDF ingestion, chunking, embeddings, vector search and synthesis.

Run the backend tests from the backend directory:

```bash
pytest -q
```

**Recorded T-019 test results:**
- Automated API test run: **14 passed**.
- Manual functional checks: **10 passed**.

Manual checks covered greetings, general questions, business-idea analysis, risk assessment, follow-up context, contrarian reasoning, incomplete-information handling, single-document understanding, multi-document comparison and conversation isolation.

These are the results recorded during the project test session; rerun the tests against the exact version you intend to submit.

## Current development status

- [x] React and Vite frontend
- [x] FastAPI backend
- [x] Four specialised agent perspectives
- [x] Parallel independent agent analysis
- [x] One controlled discussion round
- [x] Evidence/context check and final synthesis
- [x] Direct conversational routing for greetings and general questions
- [x] PDF text extraction and chunking
- [x] Embedding generation and FAISS similarity search
- [x] SQLite conversation and document persistence
- [x] Multi-document retrieval with per-document selection
- [x] Source and page metadata for document citations
- [x] Conversation listing, retrieval and deletion endpoints
- [x] T-019 automated and manual test runs recorded

## Important limitations

- All four agents share the same underlying foundation model. Different prompts do not guarantee completely independent reasoning.
- The system does not perform guaranteed live fact-checking.
- One discussion round may leave disagreements unresolved.
- Retrieval quality depends on PDF text extraction, chunking and embedding similarity.
- Scanned PDFs without an OCR text layer are not readable by the current ingestion flow.
- Retrieved content and AI-generated responses can be incomplete, incorrect or unsupported. Users should review important information.
- SQLite and local upload storage are intended for the current application setup; production deployment would require additional operational, security and scaling work.

## Project principle

MULTI-MIND supports human decision-making. It does not make decisions on behalf of the user.

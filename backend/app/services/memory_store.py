"""SQLite-backed conversation and document memory for MULTI-MIND."""
import json
import os
import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(os.getenv("MULTIMIND_DB_PATH", Path(__file__).resolve().parents[2] / "data" / "multi_mind.db"))


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS conversations (
            id TEXT PRIMARY KEY, title TEXT NOT NULL DEFAULT 'New conversation', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
            role TEXT NOT NULL CHECK(role IN ('user','assistant')), content TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id, id);
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
            sha256 TEXT NOT NULL, filename TEXT NOT NULL, stored_path TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(conversation_id, sha256)
        );
        CREATE TABLE IF NOT EXISTS document_chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT, document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
            chunk_index INTEGER NOT NULL, chunk_id TEXT, session_id TEXT, page_number INTEGER, text TEXT NOT NULL, embedding_json TEXT NOT NULL,
            UNIQUE(document_id, chunk_index)
        );
        CREATE INDEX IF NOT EXISTS idx_chunks_document ON document_chunks(document_id);
        """)


def ensure_conversation(conversation_id: str):
    with connect() as db:
        db.execute("INSERT OR IGNORE INTO conversations(id) VALUES (?)", (conversation_id,))
        db.execute("UPDATE conversations SET updated_at=CURRENT_TIMESTAMP WHERE id=?", (conversation_id,))


def add_message(conversation_id: str, role: str, content: str):
    if not content:
        return
    with connect() as db:
        db.execute("INSERT OR IGNORE INTO conversations(id) VALUES (?)", (conversation_id,))
        db.execute("INSERT INTO messages(conversation_id,role,content) VALUES (?,?,?)", (conversation_id, role, content))
        db.execute("UPDATE conversations SET updated_at=CURRENT_TIMESTAMP, title=CASE WHEN title='New conversation' AND ?='user' THEN substr(?,1,72) ELSE title END WHERE id=?", (role, content, conversation_id))


def get_history(conversation_id: str, limit: int = 12) -> list[dict[str, str]]:
    with connect() as db:
        rows = db.execute("SELECT role,content FROM messages WHERE conversation_id=? ORDER BY id DESC LIMIT ?", (conversation_id, limit)).fetchall()
    return [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]


def save_document(conversation_id: str, sha256: str, filename: str, stored_path: str, chunks: list[dict], embeddings: list[list[float]]):
    with connect() as db:
        db.execute("INSERT OR IGNORE INTO conversations(id) VALUES (?)", (conversation_id,))
        db.execute("INSERT OR IGNORE INTO documents(conversation_id,sha256,filename,stored_path) VALUES (?,?,?,?)", (conversation_id, sha256, filename, stored_path))
        doc = db.execute("SELECT id FROM documents WHERE conversation_id=? AND sha256=?", (conversation_id, sha256)).fetchone()
        doc_id = doc["id"]
        for index, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            db.execute("INSERT OR IGNORE INTO document_chunks(document_id,chunk_index,chunk_id,session_id,page_number,text,embedding_json) VALUES (?,?,?,?,?,?,?)", (doc_id, index, chunk.get("chunk_id"), chunk.get("session_id"), chunk.get("page_number"), chunk["text"], json.dumps(embedding)))
    return doc_id


def get_document_chunks(conversation_id: str) -> list[tuple[dict[str, Any], list[float]]]:
    with connect() as db:
        rows = db.execute("""SELECT d.filename,c.chunk_id,c.session_id,c.page_number,c.text,c.embedding_json
            FROM document_chunks c JOIN documents d ON d.id=c.document_id
            WHERE d.conversation_id=? ORDER BY d.id,c.chunk_index""", (conversation_id,)).fetchall()
    return [({"doc_name": r["filename"], "chunk_id": r["chunk_id"], "session_id": r["session_id"], "page_number": r["page_number"], "text": r["text"]}, json.loads(r["embedding_json"])) for r in rows]


def list_conversations() -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute("SELECT c.id,c.title,c.created_at,c.updated_at,(SELECT content FROM messages m WHERE m.conversation_id=c.id ORDER BY m.id DESC LIMIT 1) AS last_message FROM conversations c ORDER BY c.updated_at DESC").fetchall()
    return [dict(row) for row in rows]


def get_documents(conversation_id: str) -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute("SELECT filename,created_at FROM documents WHERE conversation_id=? ORDER BY id", (conversation_id,)).fetchall()
    return [dict(row) for row in rows]

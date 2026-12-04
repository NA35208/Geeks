import os
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "conversations.db")


class ConversationNotFound(Exception):
    pass


def _get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    path = db_path or os.environ.get("DAY1_DB_PATH", DEFAULT_DB_PATH)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Optional[str] = None) -> None:
    conn = _get_connection(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                owner_id TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS turns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                user_message TEXT NOT NULL,
                assistant_message TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def create_conversation(owner_id: str, db_path: Optional[str] = None) -> str:
    init_db(db_path)
    conversation_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    conn = _get_connection(db_path)
    try:
        conn.execute(
            "INSERT INTO conversations (id, owner_id, created_at) VALUES (?, ?, ?)",
            (conversation_id, owner_id, now),
        )
        conn.commit()
        return conversation_id
    finally:
        conn.close()


def load_conversation(
    conversation_id: str, owner_id: str, db_path: Optional[str] = None
) -> Dict[str, Any]:
    init_db(db_path)
    conn = _get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT id, owner_id, created_at FROM conversations WHERE id = ? AND owner_id = ?",
            (conversation_id, owner_id),
        ).fetchone()
        if row is None:
            raise ConversationNotFound(f"Conversation {conversation_id} not found for owner")
        turn_rows = conn.execute(
            "SELECT id, user_message, assistant_message, created_at FROM turns WHERE conversation_id = ? ORDER BY id ASC",
            (conversation_id,),
        ).fetchall()
        turns: List[Dict[str, Any]] = [
            {
                "id": t["id"],
                "user": t["user_message"],
                "assistant": t["assistant_message"],
                "created_at": t["created_at"],
            }
            for t in turn_rows
        ]
        return {
            "conversation_id": row["id"],
            "owner_id": row["owner_id"],
            "created_at": row["created_at"],
            "turns": turns,
        }
    finally:
        conn.close()


def append_turn(
    conversation_id: str,
    owner_id: str,
    user_message: str,
    assistant_message: str,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    load_conversation(conversation_id, owner_id, db_path)
    now = datetime.now(timezone.utc).isoformat()
    conn = _get_connection(db_path)
    try:
        cursor = conn.execute(
            "INSERT INTO turns (conversation_id, user_message, assistant_message, created_at) VALUES (?, ?, ?, ?)",
            (conversation_id, user_message, assistant_message, now),
        )
        conn.commit()
        return {
            "id": cursor.lastrowid,
            "user": user_message,
            "assistant": assistant_message,
            "created_at": now,
        }
    finally:
        conn.close()


def list_conversations(owner_id: str, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    init_db(db_path)
    conn = _get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT id, owner_id, created_at FROM conversations WHERE owner_id = ? ORDER BY created_at DESC",
            (owner_id,),
        ).fetchall()
        return [
            {
                "conversation_id": r["id"],
                "owner_id": r["owner_id"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]
    finally:
        conn.close()

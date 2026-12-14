import json
import os
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "support_actions.db")
DEFAULT_ACTION_TTL_SECONDS = int(os.environ.get("ACTION_TTL_SECONDS", "300"))


class ActionError(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code


class ConversationNotFound(ActionError):
    def __init__(self, message: str = "Conversation not found"):
        super().__init__("conversation_not_found", message, 404)


class ActionNotFound(ActionError):
    def __init__(self, message: str = "Action not found"):
        super().__init__("action_not_found", message, 404)


class ActionConflict(ActionError):
    def __init__(self, code: str, message: str):
        super().__init__(code, message, 409)


class ActionExpired(ActionError):
    def __init__(self, message: str = "Pending action has expired and cannot be confirmed."):
        super().__init__("action_expired", message, 409)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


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
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS actions (
                action_id TEXT PRIMARY KEY,
                conversation_id TEXT NOT NULL,
                owner_id TEXT NOT NULL,
                tool_name TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                summary TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                approved_at TEXT,
                completed_at TEXT,
                cancelled_at TEXT,
                ticket_id TEXT,
                last_error TEXT,
                FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def _row_to_action(row: sqlite3.Row) -> Dict[str, Any]:
    return {
        "action_id": row["action_id"],
        "conversation_id": row["conversation_id"],
        "owner_id": row["owner_id"],
        "tool_name": row["tool_name"],
        "payload": json.loads(row["payload_json"]),
        "summary": row["summary"],
        "status": row["status"],
        "created_at": row["created_at"],
        "expires_at": row["expires_at"],
        "approved_at": row["approved_at"],
        "completed_at": row["completed_at"],
        "cancelled_at": row["cancelled_at"],
        "ticket_id": row["ticket_id"],
        "last_error": row["last_error"],
    }


def create_conversation(owner_id: str, db_path: Optional[str] = None) -> str:
    init_db(db_path)
    conversation_id = str(uuid.uuid4())
    now = _utc_now().isoformat()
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
        action_rows = conn.execute(
            "SELECT * FROM actions WHERE conversation_id = ? AND owner_id = ? ORDER BY created_at ASC",
            (conversation_id, owner_id),
        ).fetchall()
        return {
            "conversation_id": row["id"],
            "owner_id": row["owner_id"],
            "created_at": row["created_at"],
            "turns": [
                {
                    "id": t["id"],
                    "user": t["user_message"],
                    "assistant": t["assistant_message"],
                    "created_at": t["created_at"],
                }
                for t in turn_rows
            ],
            "actions": [_row_to_action(a) for a in action_rows],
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
    now = _utc_now().isoformat()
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


def make_action(
    conversation_id: str,
    owner_id: str,
    tool_name: str,
    payload: Dict[str, Any],
    summary: str,
    ttl_seconds: Optional[int] = None,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Create and persist a pending action proposal without executing it."""
    init_db(db_path)
    effective_ttl = (
        ttl_seconds
        if ttl_seconds is not None
        else int(os.environ.get("ACTION_TTL_SECONDS", str(DEFAULT_ACTION_TTL_SECONDS)))
    )
    now = _utc_now()
    expires_at = now + timedelta(seconds=effective_ttl)
    action_id = f"act-{uuid.uuid4().hex[:12]}"

    conn = _get_connection(db_path)
    try:
        conn.execute(
            """
            INSERT INTO actions (
                action_id, conversation_id, owner_id, tool_name, payload_json,
                summary, status, created_at, expires_at
            ) VALUES (?, ?, ?, ?, ?, ?, 'pending', ?, ?)
            """,
            (
                action_id,
                conversation_id,
                owner_id,
                tool_name,
                json.dumps(payload, sort_keys=True),
                summary,
                now.isoformat(),
                expires_at.isoformat(),
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM actions WHERE action_id = ?", (action_id,)).fetchone()
        return _row_to_action(row)
    finally:
        conn.close()


def get_action(action_id: str, owner_id: str, db_path: Optional[str] = None) -> Dict[str, Any]:
    init_db(db_path)
    conn = _get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT * FROM actions WHERE action_id = ? AND owner_id = ?",
            (action_id, owner_id),
        ).fetchone()
        if row is None:
            raise ActionNotFound(f"Action {action_id} not found for owner")
        return _row_to_action(row)
    finally:
        conn.close()


def cancel_action(action_id: str, owner_id: str, db_path: Optional[str] = None) -> Dict[str, Any]:
    init_db(db_path)
    conn = _get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT * FROM actions WHERE action_id = ? AND owner_id = ?",
            (action_id, owner_id),
        ).fetchone()
        if row is None:
            raise ActionNotFound(f"Action {action_id} not found for owner")

        status = row["status"]
        if status == "completed":
            raise ActionConflict("action_already_completed", "Completed action cannot be cancelled.")
        if status == "cancelled":
            raise ActionConflict("action_already_cancelled", "Action is already cancelled.")
        if status in ("approved", "uncertain"):
            raise ActionConflict("action_already_approved", "Approved action cannot be cancelled.")
        if status == "expired":
            raise ActionExpired("Expired action cannot be cancelled.")

        now_iso = _utc_now().isoformat()
        conn.execute(
            "UPDATE actions SET status = 'cancelled', cancelled_at = ? WHERE action_id = ?",
            (now_iso, action_id),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM actions WHERE action_id = ?", (action_id,)).fetchone()
        return _row_to_action(updated)
    finally:
        conn.close()


def record_approval(
    action_id: str, owner_id: str, db_path: Optional[str] = None
) -> Tuple[str, Dict[str, Any]]:
    """
    Validate action state and persist approval before calling the external business API.

    Returns (transition_kind, action_dict) where transition_kind is one of:
    - "already_completed"
    - "needs_recovery"
    - "approved_now"
    """
    init_db(db_path)
    conn = _get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT * FROM actions WHERE action_id = ? AND owner_id = ?",
            (action_id, owner_id),
        ).fetchone()
        if row is None:
            raise ActionNotFound(f"Action {action_id} not found for owner")

        status = row["status"]
        if status == "cancelled":
            raise ActionConflict("action_cancelled", "Cannot confirm a cancelled action.")
        if status == "expired":
            raise ActionExpired("Pending action has expired and cannot be confirmed.")
        if status == "completed":
            return "already_completed", _row_to_action(row)
        if status in ("approved", "uncertain"):
            # Already approved actions keep their identity for recovery even after expires_at.
            return "needs_recovery", _row_to_action(row)

        now = _utc_now()
        expires_at = datetime.fromisoformat(row["expires_at"])
        if now > expires_at:
            conn.execute(
                "UPDATE actions SET status = 'expired', last_error = ? WHERE action_id = ?",
                ("Pending proposal expired before approval.", action_id),
            )
            conn.commit()
            raise ActionExpired("Pending action has expired and cannot be confirmed.")

        now_iso = now.isoformat()
        conn.execute(
            "UPDATE actions SET status = 'approved', approved_at = ?, last_error = NULL WHERE action_id = ?",
            (now_iso, action_id),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM actions WHERE action_id = ?", (action_id,)).fetchone()
        return "approved_now", _row_to_action(updated)
    finally:
        conn.close()


def mark_action_uncertain(
    action_id: str, owner_id: str, error_message: str, db_path: Optional[str] = None
) -> Dict[str, Any]:
    init_db(db_path)
    conn = _get_connection(db_path)
    try:
        conn.execute(
            "UPDATE actions SET status = 'uncertain', last_error = ? WHERE action_id = ? AND owner_id = ?",
            (error_message, action_id, owner_id),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM actions WHERE action_id = ?", (action_id,)).fetchone()
        return _row_to_action(row)
    finally:
        conn.close()


def mark_action_completed(
    action_id: str, owner_id: str, ticket_id: str, db_path: Optional[str] = None
) -> Dict[str, Any]:
    init_db(db_path)
    now_iso = _utc_now().isoformat()
    conn = _get_connection(db_path)
    try:
        conn.execute(
            """
            UPDATE actions
            SET status = 'completed', ticket_id = ?, completed_at = ?, last_error = NULL
            WHERE action_id = ? AND owner_id = ?
            """,
            (ticket_id, now_iso, action_id, owner_id),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM actions WHERE action_id = ?", (action_id,)).fetchone()
        return _row_to_action(row)
    finally:
        conn.close()

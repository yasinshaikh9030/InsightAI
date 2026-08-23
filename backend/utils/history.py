import json
import logging
import threading
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy import text
from backend.config import DATABASE_DIR
from backend.database import engine

logger = logging.getLogger(__name__)
HISTORY_FILE = DATABASE_DIR / "history.json"

def _ensure_history_file():
    if not HISTORY_FILE.exists():
        with open(HISTORY_FILE, "w") as f:
            json.dump({}, f)

def _init_db_history_table():
    """Creates the persistent chat history table in Neon PostgreSQL if not exists."""
    try:
        with engine.connect() as conn:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS insightai_chat_history (
                    id SERIAL PRIMARY KEY,
                    session_id VARCHAR(128) NOT NULL,
                    role VARCHAR(32) NOT NULL,
                    content TEXT NOT NULL,
                    charts_json TEXT,
                    timestamp VARCHAR(64) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_chat_history_session ON insightai_chat_history(session_id);
            """))
            conn.commit()
    except Exception as e:
        logger.debug(f"DB chat history init notice: {e}")

# Run non-blocking initialization of DB chat table
threading.Thread(target=_init_db_history_table, daemon=True).start()

def _save_to_db_async(session_id: str, role: str, content: str, charts: list, timestamp: str):
    try:
        charts_str = json.dumps(charts) if charts else None
        with engine.connect() as conn:
            conn.execute(
                text("""
                    INSERT INTO insightai_chat_history (session_id, role, content, charts_json, timestamp)
                    VALUES (:session_id, :role, :content, :charts_json, :timestamp)
                """),
                {
                    "session_id": session_id,
                    "role": role,
                    "content": content,
                    "charts_json": charts_str,
                    "timestamp": timestamp
                }
            )
            conn.commit()
    except Exception as e:
        logger.debug(f"Failed to persist chat message to database: {e}")

def load_all_history() -> Dict[str, Any]:
    _ensure_history_file()
    try:
        with open(HISTORY_FILE, "r") as f:
            data = json.load(f)
            if data:
                return data
    except Exception:
        data = {}

    # If local history is empty (e.g. after container redeployment on Railway), restore from DB
    try:
        with engine.connect() as conn:
            rows = conn.execute(text("SELECT session_id, role, content, charts_json, timestamp FROM insightai_chat_history ORDER BY id ASC")).fetchall()
            if rows:
                restored = {}
                for r in rows:
                    sid, role, content, charts_json, ts = r[0], r[1], r[2], r[3], r[4]
                    if sid not in restored:
                        restored[sid] = {"created_at": ts, "messages": []}
                    charts = json.loads(charts_json) if charts_json else []
                    restored[sid]["messages"].append({
                        "role": role,
                        "content": content,
                        "charts": charts,
                        "timestamp": ts
                    })
                save_all_history(restored)
                return restored
    except Exception as e:
        logger.debug(f"Could not restore history from DB: {e}")

    return data or {}

def save_all_history(history_data: Dict[str, Any]):
    _ensure_history_file()
    with open(HISTORY_FILE, "w") as f:
        json.dump(history_data, f, indent=2)

def save_chat_message(session_id: str, role: str, content: str, charts: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
    history = load_all_history()
    ts = str(datetime.now())
    
    if session_id not in history:
        history[session_id] = {
            "created_at": ts,
            "messages": []
        }
        
    message = {
        "role": role,
        "content": content,
        "charts": charts or [],
        "timestamp": ts
    }
    
    history[session_id]["messages"].append(message)
    save_all_history(history)

    # Save to PostgreSQL asynchronously to keep latency at 0ms
    threading.Thread(
        target=_save_to_db_async,
        args=(session_id, role, content, charts or [], ts),
        daemon=True
    ).start()

    return history[session_id]["messages"]

def load_chat_history(session_id: str) -> List[Dict[str, Any]]:
    history = load_all_history()
    if session_id in history:
        return history[session_id]["messages"]
    return []

def delete_chat_history(session_id: str):
    history = load_all_history()
    if session_id in history:
        del history[session_id]
        save_all_history(history)
    
    # Also remove from DB
    def _delete_db():
        try:
            with engine.connect() as conn:
                conn.execute(text("DELETE FROM insightai_chat_history WHERE session_id = :sid"), {"sid": session_id})
                conn.commit()
        except Exception:
            pass
    threading.Thread(target=_delete_db, daemon=True).start()

def list_chat_sessions() -> List[Dict[str, Any]]:
    history = load_all_history()
    sessions = []
    for sid, details in history.items():
        title = "New Conversation"
        messages = details.get("messages", [])
        user_msgs = [m for m in messages if m["role"] == "user"]
        if user_msgs:
            first_msg = user_msgs[0]["content"]
            title = first_msg[:40] + "..." if len(first_msg) > 40 else first_msg
            
        sessions.append({
            "session_id": sid,
            "title": title,
            "created_at": details.get("created_at"),
            "message_count": len(messages)
        })
    sessions.sort(key=lambda x: x["created_at"] or "", reverse=True)
    return sessions

def load_all_messages_combined() -> List[Dict[str, Any]]:
    """Loads all chat messages across all stored conversations."""
    history = load_all_history()
    all_messages = []
    for sid, details in history.items():
        messages = details.get("messages", [])
        for m in messages:
            msg_copy = dict(m)
            msg_copy["session_id"] = sid
            all_messages.append(msg_copy)
            
    all_messages.sort(key=lambda x: x.get("timestamp") or "")
    return all_messages

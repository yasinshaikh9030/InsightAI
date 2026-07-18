import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
from backend.config import DATABASE_DIR

HISTORY_FILE = DATABASE_DIR / "history.json"

def _ensure_history_file():
    if not HISTORY_FILE.exists():
        with open(HISTORY_FILE, "w") as f:
            json.dump({}, f)

def load_all_history() -> Dict[str, Any]:
    _ensure_history_file()
    try:
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return {}

def save_all_history(history_data: Dict[str, Any]):
    _ensure_history_file()
    with open(HISTORY_FILE, "w") as f:
        json.dump(history_data, f, indent=2)

def save_chat_message(session_id: str, role: str, content: str, charts: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
    history = load_all_history()
    
    if session_id not in history:
        history[session_id] = {
            "created_at": str(datetime.now()),
            "messages": []
        }
        
    message = {
        "role": role,
        "content": content,
        "charts": charts or [],
        "timestamp": str(datetime.now())
    }
    
    history[session_id]["messages"].append(message)
    save_all_history(history)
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

def list_chat_sessions() -> List[Dict[str, Any]]:
    history = load_all_history()
    sessions = []
    for sid, details in history.items():
        # Get first user message as title or fallback to session_id
        title = "New Conversation"
        messages = details.get("messages", [])
        user_msgs = [m for m in messages if m["role"] == "user"]
        if user_msgs:
            first_msg = user_msgs[0]["content"]
            title = first_msg[:40] + "..." if len(first_msg) > 40 else first_msg
            
        sessions.append({
            "session_id": sid,
            "title": title,
            "created_at": details.get("created_at")
        })
    # Sort by created_at descending
    sessions.sort(key=lambda x: x["created_at"] or "", reverse=True)
    return sessions

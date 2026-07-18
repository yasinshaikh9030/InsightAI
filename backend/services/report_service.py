from backend.utils.history import load_chat_history
from datetime import datetime
from typing import Optional

def generate_session_report(session_id: str) -> Optional[str]:
    """
    Compiles all messages in a conversation session into a readable Markdown report.
    """
    messages = load_chat_history(session_id)
    if not messages:
        return None
    
    report_parts = [
        "# InsightAI Analytics Executive Summary Report",
        f"**Date Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"**Session ID:** {session_id}",
        "\n---\n"
    ]
    
    for msg in messages:
        role = "User Query" if msg["role"] == "user" else "InsightAI Analyst"
        timestamp = msg.get("timestamp", "")
        # Format timestamp if present
        try:
            dt = datetime.fromisoformat(timestamp)
            time_str = dt.strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            time_str = timestamp
            
        report_parts.append(f"### {role} ({time_str})")
        report_parts.append(msg["content"])
        
        # Mention charts if present
        if msg.get("charts"):
            report_parts.append("\n**Attached Visualizations:**")
            for c in msg["charts"]:
                report_parts.append(f"- Chart: *{c.get('title')}* (Type: {c.get('type')})")
                
        report_parts.append("\n---\n")
        
    # Append report footer
    report_parts.append("\n*Report compiled by InsightAI Business Analytics engine.*")
    
    return "\n".join(report_parts)

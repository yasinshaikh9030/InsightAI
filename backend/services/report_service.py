from backend.utils.history import load_chat_history
from datetime import datetime
from typing import Optional
import fitz  # PyMuPDF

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


def generate_session_report_pdf(session_id: str) -> Optional[bytes]:
    """Build the session report as a downloadable PDF document."""
    report = generate_session_report(session_id)
    if not report:
        return None

    document = fitz.open()
    page_width, page_height = fitz.paper_size("a4")
    margin = 50
    usable_width = page_width - (2 * margin)
    cursor_y = margin
    line_height = 15
    font_size = 10

    # Keep the report legible in PyMuPDF's built-in PDF font, which does not
    # contain every Unicode glyph that may appear in a chat response.
    lines = []
    for paragraph in report.splitlines():
        encoded = paragraph.encode("latin-1", "replace").decode("latin-1")
        if not encoded:
            lines.append("")
            continue
        wrapped = fitz.get_text_length(encoded, fontname="helv", fontsize=font_size)
        if wrapped <= usable_width:
            lines.append(encoded)
            continue

        words = encoded.split()
        current_line = ""
        for word in words:
            candidate = f"{current_line} {word}".strip()
            if current_line and fitz.get_text_length(candidate, fontname="helv", fontsize=font_size) > usable_width:
                lines.append(current_line)
                current_line = word
            else:
                current_line = candidate
        if current_line:
            lines.append(current_line)

    page = document.new_page(width=page_width, height=page_height)
    for line in lines:
        if cursor_y + line_height > page_height - margin:
            page = document.new_page(width=page_width, height=page_height)
            cursor_y = margin
        page.insert_text((margin, cursor_y), line, fontname="helv", fontsize=font_size)
        cursor_y += line_height

    pdf_bytes = document.tobytes(garbage=4, deflate=True)
    document.close()
    return pdf_bytes

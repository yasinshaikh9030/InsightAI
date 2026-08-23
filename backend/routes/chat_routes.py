from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import PlainTextResponse
from backend.models import ChatRequest, ChatResponse
from backend.services.llm_service import run_analytics_agent
from backend.services.report_service import generate_session_report
from backend.utils.history import load_chat_history, delete_chat_history, list_chat_sessions, load_all_messages_combined
import uuid

router = APIRouter(prefix="/api/chat", tags=["Chat & Agent Analytics"])

@router.post("", response_model=ChatResponse)
async def chat_interaction(request: ChatRequest):
    session_id = request.session_id or str(uuid.uuid4())
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
        
    try:
        response = run_analytics_agent(request.message, session_id)
        return response
    except ValueError as ve:
        # e.g., GEMINI_API_KEY missing
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent Error: {str(e)}")

@router.get("/sessions")
async def get_conversations_list():
    try:
        return list_chat_sessions()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history/all")
async def get_all_history():
    """Returns all chat messages across all sessions in chronological order."""
    try:
        return load_all_messages_combined()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history/{session_id}")
async def get_session_history(session_id: str):
    try:
        return load_chat_history(session_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/history/{session_id}")
async def clear_session_history(session_id: str):
    try:
        delete_chat_history(session_id)
        return {"status": "success", "message": f"Session {session_id} deleted."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/report/{session_id}", response_class=PlainTextResponse)
async def download_session_report(session_id: str):
    try:
        report = generate_session_report(session_id)
        if not report:
            raise HTTPException(status_code=404, detail="No history found for session.")
        
        # PlainTextResponse makes it easy for the frontend to receive and save as a file
        return report
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

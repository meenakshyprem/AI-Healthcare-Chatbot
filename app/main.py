import json
import uuid
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends
from app.security import check_api_key, rate_limit
from app import rag
from app.chat import get_reply
from app.llm import ask_with_context
from app.schemas import (
    StartResponse,
    MessageRequest,
    MessageResponse,
    DocChatRequest,
)

TEMPLATE = json.loads(
    (Path(__file__).parent.parent / "data" / "healthcare_template.json").read_text()
)

app = FastAPI(title="OmniMind AI - Healthcare", dependencies=[Depends(rate_limit)])
sessions = {}

SUGGESTIONS = [
    "Show project overview",
    "Show datasets",
    "Explain algorithms",
    "Give API endpoints",
    "Explain RAG workflow",
    "Prepare 12-week plan",
]


@app.post("/api/chat/start", response_model=StartResponse)
def start():
    sid = str(uuid.uuid4())
    sessions[sid] = []
    return StartResponse(
        session_id=sid,
        message="Welcome to OmniMind AI. I help you explore a Healthcare AI project. What would you like to see?",
        suggestions=SUGGESTIONS,
    )


@app.post("/api/chat/message", response_model=MessageResponse)
def message(req: MessageRequest):
    if req.session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    history = sessions[req.session_id]
    reply = get_reply(req.message, TEMPLATE, history)
    history.append({"role": "user", "content": req.message})
    history.append({"role": "assistant", "content": reply})
    return MessageResponse(reply=reply, suggestions=SUGGESTIONS)


@app.get("/api/project")
def project():
    return TEMPLATE


@app.post("/api/documents/upload", dependencies=[Depends(check_api_key)])
async def upload(session_id: str = Form(...), file: UploadFile = File(...)):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    if not file.filename.lower().endswith((".pdf", ".txt")):
        raise HTTPException(status_code=400, detail="Only PDF or TXT files allowed")
    data = await file.read()
    text = rag.extract_text(file.filename, data)
    if not text.strip():
        raise HTTPException(status_code=400, detail="No text found in file")
    n = rag.add_document(session_id, text)
    return {"message": "Document uploaded", "chunks": n}


@app.post("/api/documents/chat", dependencies=[Depends(check_api_key)])
def doc_chat(req: DocChatRequest):
    if req.session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    chunks = rag.search(req.session_id, req.question)
    if not chunks:
        raise HTTPException(status_code=400, detail="Upload a document first")
    try:
        answer = ask_with_context(req.question, chunks)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"LLM error: {e}")
    return {"answer": answer, "sources": chunks}
@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).parent.parent / "static" / "index.html")
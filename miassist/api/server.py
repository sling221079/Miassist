"""
FastAPI 接口层
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from pipeline.orchestrator import run_pipeline

app = FastAPI(
    title="MiAssist API",
    description="多 Agent 企业智能工单自动化平台",
    version="1.0.0",
)


class ChatRequest(BaseModel):
    user_input: str
    session_id: Optional[str] = None
    history: Optional[List[dict]] = []


class ChatResponse(BaseModel):
    status: str
    reply: Optional[str]
    need_clarify: bool
    clarify_question: Optional[str]
    ticket_id: Optional[str]
    intent: Optional[str]


@app.get("/")
def root():
    return {"message": "MiAssist 运行中 🚀", "version": "1.0.0"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """主对话接口"""
    try:
        result = run_pipeline(
            user_input=req.user_input,
            session_history=req.history,
        )
        return ChatResponse(
            status=result["status"],
            reply=result.get("reply"),
            need_clarify=result.get("need_clarify", False),
            clarify_question=result.get("clarify_question"),
            ticket_id=result.get("ticket", {}).get("ticket_id") if result.get("ticket") else None,
            intent=result.get("intent"),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
def health():
    return {"status": "ok"}

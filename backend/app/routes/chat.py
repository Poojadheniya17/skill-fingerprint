"""
POST /api/chat — the chat-native interface, matching E3A's philosophy of
meeting learners where they already are.
"""

from fastapi import APIRouter
from pydantic import BaseModel

from app.services.chat_service import chat_with_skill_profile

router = APIRouter()


class ChatTurn(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    learner_id: str
    message: str
    history: list[ChatTurn] = []


@router.post("/")
def chat(req: ChatRequest):
    history_dicts = [{"role": t.role, "content": t.content} for t in req.history]
    reply = chat_with_skill_profile(req.learner_id, req.message, history_dicts)
    return {"reply": reply}

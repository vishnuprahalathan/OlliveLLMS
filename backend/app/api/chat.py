from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import delete
from uuid import UUID
from typing import List

from app.db.session import get_db
from app.schemas.chat import ChatRequest, ConversationResponse, ConversationHistoryResponse
from app.services.chat_service import ChatService
from app.models.chat import Conversation, InferenceLog

router = APIRouter()

@router.post("/completions/stream")
async def chat_completion_stream(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    """
    Primary endpoint for streaming chat completions.
    """
    service = ChatService(db)
    # Use the existing streaming implementation for real‑time output
    return StreamingResponse(
        service.stream_chat(
            message=request.message,
            provider_name=request.provider,
            model_name=request.model,
            conversation_id=request.conversation_id
        ),
        media_type="text/event-stream"
    )

@router.get("/conversations", response_model=List[ConversationResponse])
async def list_conversations(db: AsyncSession = Depends(get_db)):
    """List all conversations."""
    result = await db.execute(select(Conversation).order_by(Conversation.updated_at.desc()))
    return result.scalars().all()

@router.get("/conversations/{conversation_id}", response_model=ConversationHistoryResponse)
async def get_conversation(conversation_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get full history of a specific conversation."""
    result = await db.execute(select(Conversation).where(Conversation.id == conversation_id))
    conv = result.scalar_one_or_none()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conv

@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: UUID, db: AsyncSession = Depends(get_db)):
    """Delete a conversation."""
    await db.execute(delete(Conversation).where(Conversation.id == conversation_id))
    await db.commit()
    return {"status": "success"}

@router.get("/logs/summary")
async def get_logs_summary(db: AsyncSession = Depends(get_db)):
    """Simple endpoint to get a quick summary of inference logs (for the UI dashboard)."""
    result = await db.execute(select(InferenceLog).order_by(InferenceLog.created_at.desc()).limit(100))
    logs = result.scalars().all()
    
    total_latency = sum(l.latency_ms for l in logs)
    total_tokens = sum((l.prompt_tokens or 0) + (l.completion_tokens or 0) for l in logs)
    count = len(logs)
    
    return {
        "recent_requests": count,
        "avg_latency_ms": (total_latency / count) if count > 0 else 0,
        "total_tokens_recently": total_tokens
    }

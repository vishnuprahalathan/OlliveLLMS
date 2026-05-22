from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import UUID
from datetime import datetime

# Request Schemas
class ChatRequest(BaseModel):
    conversation_id: Optional[UUID] = None
    message: str
    provider: str = Field(default="gemini", description="Provider to use: 'gemini' or 'ollama'")
    model: str = Field(default="gemini-pro", description="Model name to use")
    stream: bool = True

class DeleteConversationRequest(BaseModel):
    conversation_id: UUID

# Response Schemas
class MessageResponse(BaseModel):
    id: UUID
    role: str
    content: str
    created_at: datetime
    tokens: Optional[int] = None
    
    class Config:
        from_attributes = True

class ConversationResponse(BaseModel):
    id: UUID
    title: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class ConversationHistoryResponse(BaseModel):
    id: UUID
    title: str
    messages: List[MessageResponse]
    
    class Config:
        from_attributes = True

class InferenceLogResponse(BaseModel):
    id: UUID
    provider: str
    model: str
    latency_ms: float
    prompt_tokens: Optional[int]
    completion_tokens: Optional[int]
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

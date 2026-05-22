from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from uuid import UUID
import uuid

from app.models.chat import Conversation, Message
from app.providers.gemini import GeminiProvider
from app.providers.ollama import OllamaProvider
from app.sdk.inference import InferenceSDK
from app.ingestion.worker import async_log_inference
from app.memory.sliding_window import apply_sliding_window
from app.utils.token_counter import estimate_tokens
from app.utils.pii_redactor import redact_pii

class ChatService:
    def __init__(self, db: AsyncSession):
        self.db = db
        # Initialize providers lazily or keep them in a registry
        self.providers = {
            "gemini": GeminiProvider(),
            "ollama": OllamaProvider()
        }

    async def _get_or_create_conversation(self, conversation_id: UUID | None, first_message_content: str) -> Conversation:
        if conversation_id:
            result = await self.db.execute(select(Conversation).where(Conversation.id == conversation_id))
            conv = result.scalar_one_or_none()
            if conv:
                return conv
                
        # Create new
        title = " ".join(first_message_content.split()[:5]) + "..."
        conv = Conversation(id=conversation_id or uuid.uuid4(), title=title)
        self.db.add(conv)
        await self.db.commit()
        await self.db.refresh(conv)
        return conv

    async def _save_message(self, conversation_id: UUID, role: str, content: str) -> Message:
        redacted_content = redact_pii(content)
        msg = Message(
            conversation_id=conversation_id,
            role=role,
            content=redacted_content,
            tokens=estimate_tokens(redacted_content)
        )
        self.db.add(msg)
        await self.db.commit()
        return msg

    async def get_history(self, conversation_id: UUID) -> list[dict]:
        result = await self.db.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc())
        )
        messages = result.scalars().all()
        return [{"role": m.role, "content": m.content} for m in messages]

    async def stream_chat(
        self, 
        message: str, 
        provider_name: str, 
        model_name: str, 
        conversation_id: UUID | None = None
    ) -> AsyncGenerator[str, None]:
        
        conv = await self._get_or_create_conversation(conversation_id, message)
        await self._save_message(conv.id, "user", message)
        
        raw_history = await self.get_history(conv.id)
        optimized_history = apply_sliding_window(raw_history)
        
        provider_impl = self.providers.get(provider_name.lower())
        if not provider_impl:
            yield f"Error: Provider {provider_name} not supported."
            return

        sdk = InferenceSDK(
            provider=provider_impl,
            provider_name=provider_name,
            model_name=model_name,
            session_id=conv.id,
            background_dispatcher=async_log_inference
        )

        full_response = ""
        yield f"__CONV_ID__:{conv.id}\n"
        
        try:
            async for chunk in sdk.stream_and_log(optimized_history):
                full_response += chunk
                yield chunk
        finally:
            if full_response:
                from app.db.session import AsyncSessionLocal
                async with AsyncSessionLocal() as session:
                    msg = Message(
                        conversation_id=conv.id,
                        role="assistant",
                        content=full_response,
                        tokens=estimate_tokens(full_response)
                    )
                    session.add(msg)
                    await session.commit()

import asyncio
try:
    import google.generativeai as genai
except Exception:  # pragma: no cover - optional dependency
    genai = None
from typing import AsyncGenerator, List, Dict
from .base import BaseLLMProvider
from ..core.config import settings


class GeminiProvider(BaseLLMProvider):
    """Gemini API adapter using google-generativeai SDK."""

    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
        else:
            print("Warning: GEMINI_API_KEY not set — Gemini provider will use a local fallback response")

    def _convert_messages(self, messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Converts OpenAI-style messages to Gemini format."""
        gemini_msgs = []
        for msg in messages:
            role = "user" if msg["role"] == "user" else "model"
            if msg["role"] == "system":
                role = "user"
            gemini_msgs.append({
                "role": role,
                "parts": [msg["content"]]
            })
        return gemini_msgs

    async def generate_response(self, messages: List[Dict[str, str]], model: str) -> str:
        formatted_msgs = self._convert_messages(messages)
        # If no API key is configured, return a simple local fallback.
        if not settings.GEMINI_API_KEY:
            return "[SIMULATED] This is a local fallback response from Gemini provider."

        genai_model = genai.GenerativeModel(model)
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None, lambda: genai_model.generate_content(formatted_msgs)
        )
        return response.text

    async def stream_response(self, messages: List[Dict[str, str]], model: str) -> AsyncGenerator[str, None]:
        """Stream response from Gemini by running the sync SDK in a thread."""
        formatted_msgs = self._convert_messages(messages)
        # If no API key, yield a simulated, short streamed response
        if not settings.GEMINI_API_KEY:
            simulated = "This is a streamed fallback response from Gemini provider."
            for ch in simulated.split():
                await asyncio.sleep(0.02)
                yield ch + " "
            return

        genai_model = genai.GenerativeModel(model)

        loop = asyncio.get_event_loop()
        # Collect all chunks in a background thread (the sync SDK blocks)
        chunks = await loop.run_in_executor(
            None,
            lambda: [
                chunk.text
                for chunk in genai_model.generate_content(formatted_msgs, stream=True)
                if getattr(chunk, "text", None)
            ]
        )
        # Yield each chunk back to the caller
        for text in chunks:
            yield text

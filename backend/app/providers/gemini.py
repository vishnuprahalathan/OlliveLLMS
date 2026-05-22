import google.generativeai as genai
from typing import AsyncGenerator, List, Dict
from app.providers.base import BaseLLMProvider
from app.core.config import settings

class GeminiProvider(BaseLLMProvider):
    """
    Gemini API adapter.
    Uses google-generativeai SDK.
    """
    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
        else:
            print("Warning: GEMINI_API_KEY not set")

    def _convert_messages(self, messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Converts OpenAI style messages to Gemini format."""
        gemini_msgs = []
        for msg in messages:
            role = "user" if msg["role"] == "user" else "model"
            # We map system prompts to user if model doesn't support them well, 
            # but modern Gemini supports system instructions.
            # For simplicity in this lightweight wrapper, we'll treat system as user 
            # if we are just passing raw history.
            if msg["role"] == "system":
                role = "user" 
            
            gemini_msgs.append({
                "role": role,
                "parts": [msg["content"]]
            })
        return gemini_msgs

    async def generate_response(self, messages: List[Dict[str, str]], model: str) -> str:
        formatted_msgs = self._convert_messages(messages)
        genai_model = genai.GenerativeModel(model)
        # using sync generation here, could use async if available
        response = genai_model.generate_content(formatted_msgs)
        return response.text

    async def stream_response(self, messages: List[Dict[str, str]], model: str) -> AsyncGenerator[str, None]:
        formatted_msgs = self._convert_messages(messages)
        genai_model = genai.GenerativeModel(model)
        
        response = genai_model.generate_content(formatted_msgs, stream=True)
        # Using a thread/sync iterator trick since standard genai stream isn't fully async-native 
        # For a truly production-grade we'd use their async client if available or wrap in threadpool
        for chunk in response:
            if chunk.text:
                yield chunk.text

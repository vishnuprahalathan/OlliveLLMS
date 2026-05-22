import httpx
import json
import asyncio
from typing import AsyncGenerator, List, Dict
from app.providers.base import BaseLLMProvider
from app.core.config import settings

class OllamaProvider(BaseLLMProvider):
    """
    Local Ollama adapter. 
    Prioritizes non-blocking HTTP requests via httpx.
    """
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.client = httpx.AsyncClient(timeout=60.0)

    async def generate_response(self, messages: List[Dict[str, str]], model: str) -> str:
        payload = {
            "model": model,
            "messages": messages,
            "stream": False
        }
        try:
            response = await self.client.post(f"{self.base_url}/api/chat", json=payload)
            response.raise_for_status()
            return response.json()["message"]["content"]
        except Exception:
            # Local fallback
            return "[SIMULATED] Ollama not available — returning a fallback response."

    async def stream_response(self, messages: List[Dict[str, str]], model: str) -> AsyncGenerator[str, None]:
        payload = {
            "model": model,
            "messages": messages,
            "stream": True
        }
        
        try:
            async with self.client.stream("POST", f"{self.base_url}/api/chat", json=payload) as response:
                response.raise_for_status()
                async for chunk in response.aiter_lines():
                    if chunk:
                        try:
                            data = json.loads(chunk)
                            if "message" in data and "content" in data["message"]:
                                yield data["message"]["content"]
                        except json.JSONDecodeError:
                            continue
        except Exception:
            # Yield a small simulated stream if Ollama isn't reachable
            simulated = "This is a streamed fallback response from Ollama provider."
            for part in simulated.split():
                await asyncio.sleep(0.02)
                yield part + " "
            return

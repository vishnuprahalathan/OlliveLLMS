from abc import ABC, abstractmethod
from typing import AsyncGenerator, Dict, Any, List

class BaseLLMProvider(ABC):
    """Adapter interface for LLM providers."""
    
    @abstractmethod
    async def generate_response(self, messages: List[Dict[str, str]], model: str) -> str:
        """Synchronous-like generation."""
        pass
        
    @abstractmethod
    async def stream_response(self, messages: List[Dict[str, str]], model: str) -> AsyncGenerator[str, None]:
        """Streaming generation for low latency."""
        pass

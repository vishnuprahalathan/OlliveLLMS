import time
from typing import AsyncGenerator, List, Dict, Callable
from uuid import UUID
from app.providers.base import BaseLLMProvider
from app.utils.token_counter import estimate_tokens

class InferenceSDK:
    """
    Lightweight wrapper around providers to capture latency,
    tokens, and dispatch logs asynchronously.
    """
    def __init__(self, provider: BaseLLMProvider, provider_name: str, model_name: str, session_id: UUID, background_dispatcher: Callable):
        self.provider = provider
        self.provider_name = provider_name
        self.model_name = model_name
        self.session_id = session_id
        self.dispatch = background_dispatcher

    async def stream_and_log(self, messages: List[Dict[str, str]]) -> AsyncGenerator[str, None]:
        start_time = time.perf_counter()
        prompt_text = "".join([m["content"] for m in messages])
        prompt_tokens = estimate_tokens(prompt_text)
        
        full_response = ""
        status = "success"
        error_msg = None

        try:
            async for chunk in self.provider.stream_response(messages, self.model_name):
                full_response += chunk
                yield chunk
        except Exception as e:
            status = "error"
            error_msg = str(e)
            raise e
        finally:
            latency_ms = (time.perf_counter() - start_time) * 1000
            completion_tokens = estimate_tokens(full_response)
            
            # Fire-and-forget logging to the ingestion pipeline
            self.dispatch(
                session_id=self.session_id,
                provider=self.provider_name,
                model=self.model_name,
                latency_ms=latency_ms,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                status=status,
                error_message=error_msg
            )

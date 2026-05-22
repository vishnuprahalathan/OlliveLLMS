from uuid import UUID
from typing import Optional
import asyncio
from app.db.session import AsyncSessionLocal
from app.models.chat import InferenceLog
from app.observability.metrics import LLM_REQUESTS, LLM_LATENCY, LLM_TOKENS

async def async_log_inference(
    session_id: UUID,
    provider: str,
    model: str,
    latency_ms: float,
    prompt_tokens: int,
    completion_tokens: int,
    status: str,
    error_message: Optional[str] = None
):
    """
    Background worker function to write logs to PostgreSQL and update Prometheus metrics.
    By running this in the background, we don't penalize user-facing latency.
    """
    # 1. Update Prometheus Metrics (in-memory, very fast)
    LLM_REQUESTS.labels(provider=provider, model=model, status=status).inc()
    LLM_LATENCY.labels(provider=provider, model=model).observe(latency_ms / 1000.0)
    
    if status == "success":
        LLM_TOKENS.labels(provider=provider, type="prompt").inc(prompt_tokens)
        LLM_TOKENS.labels(provider=provider, type="completion").inc(completion_tokens)

    # 2. Persist to DB (I/O bound, handled asynchronously)
    try:
        async with AsyncSessionLocal() as db:
            log_entry = InferenceLog(
                session_id=session_id,
                provider=provider,
                model=model,
                latency_ms=latency_ms,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                status=status,
                error_message=error_message
            )
            db.add(log_entry)
            await db.commit()
    except Exception as e:
        # If logging fails, we just print for now. A robust system would use a DLQ.
        print(f"Failed to ingest log: {e}")

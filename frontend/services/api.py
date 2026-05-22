import os
import requests
import json
from typing import Iterator

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def stream_chat(message: str, provider: str, model: str, conversation_id: str | None = None) -> Iterator[str]:
    """Send a streaming request to the backend and yield decoded lines.

    This helper yields decoded text lines. It handles Server-Sent-Events style
    payloads (`data: ...`) and normal chunked responses. In case of an HTTP
    error, yields a single line prefixed with `__ERROR__:`.
    """
    payload = {
        "message": message,
        "provider": provider,
        "model": model,
        "stream": True,
    }
    if conversation_id:
        payload["conversation_id"] = conversation_id

    url = f"{BACKEND_URL}/api/v1/chat/completions/stream"

    try:
        with requests.post(url, json=payload, stream=True, timeout=60) as response:
            try:
                response.raise_for_status()
            except Exception as e:
                # Yield a clear error marker the UI can show
                yield f"__ERROR__:{e}"
                return

            for raw in response.iter_lines(decode_unicode=True):
                if not raw:
                    continue
                line = raw
                # strip SSE prefix if present
                if line.startswith("data:"):
                    line = line[len("data:"):].strip()
                yield line
    except Exception as e:
        yield f"__ERROR__:{e}"

def get_conversations():
    response = requests.get(f"{BACKEND_URL}/api/v1/chat/conversations")
    if response.status_code == 200:
        return response.json()
    return []

def get_conversation_history(conversation_id: str):
    response = requests.get(f"{BACKEND_URL}/api/v1/chat/conversations/{conversation_id}")
    if response.status_code == 200:
        return response.json()
    return None

def delete_conversation(conversation_id: str):
    response = requests.delete(f"{BACKEND_URL}/api/v1/chat/conversations/{conversation_id}")
    return response.status_code == 200

def get_logs_summary():
    response = requests.get(f"{BACKEND_URL}/api/v1/chat/logs/summary")
    if response.status_code == 200:
        return response.json()
    return {"recent_requests": 0, "avg_latency_ms": 0, "total_tokens_recently": 0}

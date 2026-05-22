import os
import requests
import json
from typing import Iterator

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

def stream_chat(message: str, provider: str, model: str, conversation_id: str | None = None) -> Iterator[str]:
    """
    Streams the chat response from the FastAPI backend.
    """
    payload = {
        "message": message,
        "provider": provider,
        "model": model,
        "stream": True
    }
    if conversation_id:
        payload["conversation_id"] = conversation_id

    url = f"{BACKEND_URL}/api/v1/chat/completions/stream"
    
    with requests.post(url, json=payload, stream=True) as response:
        response.raise_for_status()
        for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
            if chunk:
                yield chunk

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

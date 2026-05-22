from typing import List, Dict
from app.core.config import settings

def apply_sliding_window(messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """
    Memory Optimization 1: Sliding Window
    Only keep the most recent N messages to avoid context bloat and high inference costs.
    Always retain the system prompt if it exists.
    """
    if not messages:
        return []

    system_prompt = None
    if messages[0].get("role") == "system":
        system_prompt = messages[0]
        history = messages[1:]
    else:
        history = messages

    # Keep only the last N messages
    n = settings.MAX_CONTEXT_MESSAGES
    trimmed_history = history[-n:] if len(history) > n else history

    result = []
    if system_prompt:
        result.append(system_prompt)
    result.extend(trimmed_history)
    
    return result

# Note: Further optimizations like 'Summary Memory' can be implemented here,
# where we call an LLM to summarize 'history[:-n]' and prepend it.

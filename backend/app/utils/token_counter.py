def estimate_tokens(text: str) -> int:
    """
    Extremely fast & lightweight proxy for token counting.
    Real tokenizers (like tiktoken) are heavy and slow down ingestion.
    Rule of thumb: 1 token ~= 4 chars in English.
    """
    if not text:
        return 0
    return len(text) // 4

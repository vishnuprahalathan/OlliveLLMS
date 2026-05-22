from prometheus_client import Counter, Histogram

# HTTP Metrics
HTTP_REQUESTS = Counter(
    "http_requests_total", 
    "Total HTTP Requests", 
    ["method", "endpoint", "status_code"]
)

HTTP_LATENCY = Histogram(
    "http_request_duration_seconds", 
    "HTTP Request Latency", 
    ["method", "endpoint"]
)

# LLM Provider Metrics
LLM_REQUESTS = Counter(
    "llm_requests_total",
    "Total requests to LLM providers",
    ["provider", "model", "status"]
)

LLM_LATENCY = Histogram(
    "llm_request_duration_seconds",
    "LLM Request Latency in seconds",
    ["provider", "model"]
)

LLM_TOKENS = Counter(
    "llm_tokens_total",
    "Total tokens consumed",
    ["provider", "type"] # type: prompt or completion
)

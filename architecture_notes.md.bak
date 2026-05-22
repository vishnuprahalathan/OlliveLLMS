# Architecture Notes

## Ingestion Flow

The ingestion pipeline handles logging metrics from the LLM SDK without blocking the user response.
1. The user hits the chat endpoint.
2. The `InferenceSDK` yields streamed chunks directly to the client.
3. Upon completion (or failure), the SDK triggers a fire-and-forget background worker.
4. The worker validates the payload, applies PII redaction (regex based) to the final text, extracts token/latency metadata, and writes the structured `InferenceLog` row to PostgreSQL.

## Logging Strategy

We rely on two distinct logging paths:
1. **Application & Request Metrics:** Captured via `PrometheusMiddleware` running on every FastAPI request. This tracks standard HTTP metrics.
2. **Inference Metrics:** Captured by the `InferenceSDK` wrapping the LLM provider calls. This specifically extracts provider, model, latency, and token usage, which are pushed to both Prometheus counters and the PostgreSQL database.

## Scaling Considerations

- **Stateless Backend:** The FastAPI workers are completely stateless. Conversation history is loaded from PostgreSQL on every request. This allows horizontal scaling of the backend pods in Kubernetes.
- **Database Connection Pooling:** We use `asyncpg` with a connection pool to handle high concurrency during ingestion without exhausting PostgreSQL connections.
- **Observability:** Prometheus uses a pull model, so scraping `/metrics` across horizontally scaled pods happens natively via K8s Service Discovery.

## Failure Handling Assumptions

- **Provider Outages:** If Gemini or Ollama fails, the `InferenceSDK` catches the exception, streams an error message to the frontend, and logs the `status=error` to the DB for Grafana alerting.
- **Database Disconnects:** If the ingestion worker fails to write to PostgreSQL (e.g., DB restart), the log is currently dropped to avoid crashing the main thread. In a strict enterprise setting, these would fallback to a Dead Letter Queue (DLQ).

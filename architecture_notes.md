## Architecture Notes

### Ingestion flow

When a user sends a message, the backend streams responses back while recording telemetry in the background. In short:

1. Client calls the chat endpoint.
2. `InferenceSDK` streams chunks to the client.
3. After the response finishes (or on error), a background worker validates and processes the final payload.
4. The worker applies regex-based PII redaction, extracts token and latency metrics, and writes an `InferenceLog` to the database.

### Logging strategy

We separate request-level metrics from inference telemetry:

- Request metrics (HTTP counts and latencies) are recorded by `PrometheusMiddleware`.
- Inference metrics (provider, model, latency, token counts) are produced by the `InferenceSDK` and sent to Prometheus and the DB for dashboards.

### Scaling considerations

- The backend is stateless: conversation history is loaded from the DB per request, enabling horizontal scaling.
- `asyncpg` connection pooling is used to reduce DB contention under load.
- Prometheus scrapes `/metrics` from each pod; Grafana reads those metrics for visualization.

### Failure handling

- Provider outages: the SDK surfaces an error to the frontend and records `status=error` for alerting.
- DB failures: currently logs may be dropped to avoid blocking requests. For production, use a DLQ or durable buffer.

If you want, I can add a small sequence diagram or update the manifests to include Redis or a message broker for more resilient logging.

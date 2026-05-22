# OlliveLLMS

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone https://github.com/vishnuprahalathan/OlliveLLMS.git
   cd OlliveLLMS
   ```
2. **Configure Environment:**
   Copy `.env.example` to `.env` and add your `GEMINI_API_KEY` (if using Gemini).
   ```bash
   cp .env.example .env
   ```
3. **Run with Docker Compose:**
   ```bash
   docker-compose up --build -d
   ```
   Access the frontend at `http://localhost:8501`.
4. **Kubernetes Deployment (Optional):**
   Apply the manifests from the `k8s/` directory to your cluster:
   ```bash
   kubectl apply -f k8s/
   ```

## Architecture Overview

The system is designed as an event-driven, multi-provider LLMOps platform:
- **Frontend (Streamlit):** Provides a seamless UI for chat, managing conversations, and stopping streams mid-generation.
- **Backend (FastAPI):** Handles routing, provider adapters (Gemini, Ollama), and memory management via a sliding window approach.
- **Ingestion Pipeline:** Uses FastAPI BackgroundTasks to parse and extract metadata from the SDK asynchronously, applying PII redaction before pushing to the database.
- **Observability:** Exposes a `/metrics` endpoint scraped by Prometheus, visualized via Grafana.

## Schema Design Decisions

- **conversations table:** Indexed by UUID. Holds a `summary` column to compress older context for token optimization.
- **messages table:** Tied to conversations via Foreign Key. Stores raw content (post-PII redaction) and estimated token counts.
- **inference_logs table:** Fully decoupled from the chat messages. Captures `latency_ms`, `provider`, `model`, and `tokens` to enable fast, scalable aggregation for dashboards without joining heavy text tables.

## Tradeoffs Made

- **Streamlit vs. React:** Streamlit allowed for extremely rapid prototyping of the chat interface, but managing mid-stream cancellation required hacky workarounds (`st.empty()` placeholders) compared to a native WebSocket implementation.
- **BackgroundTasks vs. Celery/Kafka:** Used FastAPI's built-in background tasks for ingestion. This is perfectly fine for single-node scaling, but for a massive distributed system, a dedicated message broker (like Kafka) would be necessary to guarantee zero log loss on pod termination.

## What You Would Improve With More Time

- **Distributed Caching:** Add Redis to implement true cross-worker deduplication and caching for frequent identical prompts.
- **Advanced PII Redaction:** Replace the regex-based PII redactor with Microsoft Presidio for robust NLP-based detection.
- **Token Budgeting UI:** Add real-time visual token budget meters in the Streamlit sidebar.

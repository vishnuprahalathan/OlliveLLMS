git remote -v
git remote add origin https://github.com/vishnuprahalathan/OlliveLLMS.git
git branch -M main
git status --porcelain
git lfs track "*.bin" || true
git push -u origin main
gh repo add-collaborator vishnuprahalathan/OlliveLLMS USERNAME --permission push
# OlliveLLMOps

A small, token-efficient LLMOps demo: Streamlit frontend, FastAPI backend, and simple observability.

## Quickstart

1. Clone the repository:
   ```bash
   git clone https://github.com/vishnuprahalathan/OlliveLLMOps.git
   cd OlliveLLMOps
   ```
2. Copy environment vars (optional):
   ```bash
   cp .env.example .env
   # Edit .env to set GEMINI_API_KEY if you plan to use Gemini
   ```
3. Using Docker Compose:
   ```bash
   docker-compose up --build -d
   ```
   Frontend: http://localhost:8501

4. Or run locally (recommended for development):
   ```bash
   # backend
   python -m pip install -r backend/requirements.txt
   uvicorn backend.app.main:app --reload --port 8000

   # frontend
   python -m pip install -r frontend/requirements.txt
   streamlit run frontend/app.py
   ```

## What this project contains

- `frontend/` — Streamlit app for chat UI and basic dashboarding.
- `backend/` — FastAPI service with provider adapters, DB models, and ingestion logic.
- `k8s/`, `prometheus/`, `grafana/` — example manifests and dashboards for running in Kubernetes.

## Architecture (short)

The app is a multi-provider LLM platform with these parts:
- Streamlit frontend for user interaction.
- FastAPI backend that talks to provider adapters (Gemini, Ollama) and stores conversation history.
- Background ingestion to record inference logs and basic PII redaction.
- Prometheus metrics exposed at `/metrics` and sample Grafana dashboards.

## Design notes

- Conversations and messages are stored in the DB; `inference_logs` contains lightweight telemetry for dashboards.
- A sliding window memory reduces prompt size by keeping the most recent messages.
- BackgroundTasks are used for simple async logging; for larger scale use a message broker (Redis/Kafka).

## Development tips

- Use the provided `.devcontainer` for a consistent dev environment.
- For local quick tests, the default config uses SQLite; if you prefer PostgreSQL, set `DATABASE_URL` in `.env`.

## Submission (assignment)

This repository is prepared for submission. Recommended environment:

- **Python:** 3.11 (the devcontainer uses `python:0-3.11`).
- Use the provided `.devcontainer` or run the steps below to reproduce the CI checks locally.

Quick verification (local):

```bash
# backend
python -m pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload --port 8000 &

# frontend
python -m pip install -r frontend/requirements.txt
streamlit run frontend/app.py &

# run the verification script
python backend/verify_full.py
```

## Contributing and extras

If you want, I can add a LICENSE (MIT), CI workflow, or a CONTRIBUTING.md. Tell me which and I'll add it.

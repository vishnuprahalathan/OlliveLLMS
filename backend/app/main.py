import contextlib
from fastapi import FastAPI
from prometheus_client import make_asgi_app

from app.api import chat
from app.middleware.timing import PrometheusMiddleware
from app.db.session import engine
from app.models.base import Base

@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    # Create DB tables (Simulating Alembic for quick scaffold)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()

app = FastAPI(
    title="OlliveLLMOps",
    description="A lightweight, token-efficient LLMOps platform.",
    version="1.0.0",
    lifespan=lifespan
)

# Add Middlewares
app.add_middleware(PrometheusMiddleware)

# Mount Prometheus metrics
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# Include Routers
app.include_router(chat.router, prefix="/api/v1/chat", tags=["Chat"])

@app.get("/health")
async def health_check():
    return {"status": "ok"}

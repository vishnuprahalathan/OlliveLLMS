from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from ..core.config import settings

# Engine setup
engine_kwargs = {"echo": False}
if "sqlite" not in settings.DATABASE_URL:
    # Only set these pool options for DBs that support them (e.g., Postgres)
    engine_kwargs.update({"pool_size": 10, "max_overflow": 20})

engine = create_async_engine(
    settings.DATABASE_URL,
    **engine_kwargs
)

# Session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine, 
    expire_on_commit=False
)

async def get_db():
    """Dependency for FastAPI endpoints to get a DB session."""
    async with AsyncSessionLocal() as session:
        yield session

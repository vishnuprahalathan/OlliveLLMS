from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.config import settings

# Engine setup
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False, # Set to True for debugging SQL
    pool_size=10,
    max_overflow=20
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

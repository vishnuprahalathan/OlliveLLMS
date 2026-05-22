from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "OlliveLLMOps"
    DATABASE_URL: str = "sqlite+aiosqlite:///./ollive.db"
    GEMINI_API_KEY: str = ""
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    
    # Token optimization settings
    MAX_CONTEXT_MESSAGES: int = 5 # Sliding window size
    
    class Config:
        env_file = ".env"

settings = Settings()

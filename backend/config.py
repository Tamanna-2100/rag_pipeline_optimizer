from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    openai_api_key: str
    cohere_api_key: str = ""
    backend_port: int = 8000
    frontend_port: int = 8501
    environment: str = "development"
    max_upload_size_mb: int = 50
    allowed_extensions: str = "pdf,txt,docx,md"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings() -> Settings:
    return Settings()

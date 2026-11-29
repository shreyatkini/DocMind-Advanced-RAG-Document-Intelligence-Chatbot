from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    app_name: str = "DocMind API"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "sqlite:///./docmind.db"
    upload_dir: str = "./storage/uploads"
    max_upload_mb: int = 20
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    retrieval_top_k: int = 8
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

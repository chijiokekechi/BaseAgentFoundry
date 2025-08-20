from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    # Core
    app_name: str = "Exploratory AI Agent"
    environment: str = os.getenv("ENVIRONMENT", "dev")
    port: int = int(os.getenv("PORT", "8080"))

    # Database
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./local.db")

    # Vector store
    vector_backend: str = os.getenv("VECTOR_BACKEND", "faiss")  # 'qdrant' or 'faiss'
    qdrant_url: str = os.getenv("QDRANT_URL", "http://localhost:6333")

    # LLM / Embeddings
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    embedding_model: str = "text-embedding-3-small"
    chat_model: str = "gpt-4o-mini"

    # Guardrails
    allow_domains: List[str] = os.getenv("ALLOW_DOMAINS", "docs.python.org,pypi.org,developer.mozilla.org,arxiv.org").split(",")
    blocked_domains: List[str] = os.getenv("BLOCKED_DOMAINS", "facebook.com,tiktok.com").split(",")

    # Code exec
    code_exec_network: bool = os.getenv("CODE_EXEC_NETWORK", "false").lower() == "true"
    code_exec_timeout_s: int = int(os.getenv("CODE_EXEC_TIMEOUT_S", "15"))

    # Search
    bing_api_key: Optional[str] = os.getenv("BING_API_KEY")

settings = Settings()

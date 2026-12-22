from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    """系统配置"""
    
    # Pydantic V2 config
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  # Ignore extra env vars not defined here
    )
    
    # 数据库
    database_url: str = "postgresql://user:password@localhost:5432/globot"
    
    # OpenAI配置（使用ChatGPT）
    openai_api_key: Optional[str] = None
    openai_base_url: Optional[str] = None  # 可自定义代理/自建兼容接口
    openai_model: str = "gpt-4o-mini"
    
    # Google API (Gemini chat, vision and embeddings)
    google_api_key: Optional[str] = None
    # Gemini model for the compliance crews, document OCR and the satellite tile check.
    # gemini-2.0-flash was shut down on 2026-06-01.
    gemini_model: str = "gemini-3.8-flash"
    
    # Google Maps API (for Static Maps - can be same or different from google_api_key)
    google_maps_api_key: Optional[str] = None

    # 向量数据库
    chroma_persist_dir: str = "./data/vectordb"
    maritime_kb_persist_dir: str = "./data/vectordb/maritime"
    chroma_api_key: Optional[str] = None
    chroma_tenant: Optional[str] = None
    chroma_database: Optional[str] = None

    # 文件上传
    upload_dir: str = "./data/uploads"
    documents_upload_dir: str = "./data/uploads/documents"
    max_upload_size_mb: int = 50

    # Maritime Compliance Settings
    maritime_regulations_dir: str = "./data/maritime_regulations"

    # CrewAI Feature Flags
    document_analysis_use_crewai: bool = True
    
    # Clerk配置
    clerk_issuer_url: Optional[str] = None
    admin_whitelist: str = ""

    # 系统配置
    log_level: str = "INFO"
    debug: bool = False


@lru_cache()
def get_settings() -> Settings:
    """获取配置实例（单例模式）"""
    return Settings()

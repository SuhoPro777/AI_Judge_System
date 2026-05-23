"""
AI Judge System — Core Configuration
Barcha sozlamalar va konstantalar
"""

import os
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class SystemStatus(Enum):
    INITIALIZING = "initializing"
    READY        = "ready"
    PROCESSING   = "processing"
    ERROR        = "error"
    SHUTDOWN     = "shutdown"


class LogLevel(Enum):
    DEBUG   = "debug"
    INFO    = "info"
    WARNING = "warning"
    ERROR   = "error"


class ReasoningMode(Enum):
    FAST        = "fast"
    STANDARD    = "standard"
    DEEP        = "deep"
    EXHAUSTIVE  = "exhaustive"


@dataclass
class CoreConfig:
    system_name:   str          = "AI_Judge_System"
    version:       str          = "1.0.0"
    debug:         bool         = False
    max_workers:   int          = 8
    request_timeout: int        = 120
    max_memory_mb: int          = 4096
    reasoning_mode: ReasoningMode = ReasoningMode.STANDARD
    default_language: str       = "uz"
    supported_languages: List[str] = field(default_factory=lambda: [
        "uz", "ru", "en", "ar", "zh", "fr", "de", "es", "tr", "kk",
        "tj", "ky", "fa", "ko", "ja", "hi", "pt", "it", "pl", "nl",
    ])
    log_level:     LogLevel     = LogLevel.INFO
    log_dir:       str          = "logs"
    log_rotation_days: int      = 30
    enable_privacy_guard:          bool = True
    enable_manipulation_detection: bool = True
    session_timeout_minutes: int   = 60
    api_host:      str          = "0.0.0.0"
    api_port:      int          = 8000
    api_prefix:    str          = "/api/v1"
    cors_origins:  List[str]    = field(default_factory=lambda: ["*"])

    @classmethod
    def from_env(cls) -> "CoreConfig":
        return cls(
            debug            = os.getenv("DEBUG", "false").lower() == "true",
            api_host         = os.getenv("API_HOST", "0.0.0.0"),
            api_port         = int(os.getenv("API_PORT", "8000")),
            max_workers      = int(os.getenv("MAX_WORKERS", "8")),
            default_language = os.getenv("DEFAULT_LANGUAGE", "uz"),
            log_level        = LogLevel(os.getenv("LOG_LEVEL", "info")),
        )


@dataclass
class DatabaseConfig:
    db_url:       str = "postgresql+asyncpg://user:pass@localhost/ai_judge"
    db_pool_size: int = 10
    db_max_overflow: int = 20
    vector_db_url:  str = "http://localhost:6333"
    vector_db_name: str = "ai_judge_vectors"
    redis_url:      str = "redis://localhost:6379"
    cache_ttl:      int = 3600

    @classmethod
    def from_env(cls) -> "DatabaseConfig":
        return cls(
            db_url        = os.getenv("DATABASE_URL", "postgresql+asyncpg://user:pass@localhost/ai_judge"),
            redis_url     = os.getenv("REDIS_URL", "redis://localhost:6379"),
            vector_db_url = os.getenv("VECTOR_DB_URL", "http://localhost:6333"),
        )


@dataclass
class AIModelConfig:
    llm_provider:    str   = "openai"
    llm_model:       str   = "gpt-4o"
    llm_temperature: float = 0.1
    llm_max_tokens:  int   = 8192
    embedding_model: str   = "text-embedding-3-large"
    embedding_dim:   int   = 3072
    vision_model:    str   = "gpt-4o"
    vision_max_images: int = 10
    audio_model:     str   = "whisper-1"
    audio_language:  Optional[str] = None
    openai_api_key:  str   = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    anthropic_api_key: str = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", ""))


@dataclass
class AppConfig:
    core:      CoreConfig      = field(default_factory=CoreConfig)
    database:  DatabaseConfig  = field(default_factory=DatabaseConfig)
    ai_models: AIModelConfig   = field(default_factory=AIModelConfig)

    @classmethod
    def load(cls) -> "AppConfig":
        return cls(
            core      = CoreConfig.from_env(),
            database  = DatabaseConfig.from_env(),
            ai_models = AIModelConfig(),
        )


config = AppConfig.load()

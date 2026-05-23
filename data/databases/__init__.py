"""AI Judge System — Database Configurations"""
from typing import Dict

DB_CONFIGS: Dict[str, dict] = {
    "main": {
        "url": "postgresql+asyncpg://user:pass@localhost/ai_judge",
        "pool_size": 10,
        "echo": False,
        "tables": ["cases", "evidence", "verdicts", "users", "sessions"],
    },
    "vector": {
        "url": "http://localhost:6333",
        "collections": ["legal_docs", "evidence_embeddings", "precedents"],
        "dim": 3072,
    },
    "cache": {
        "url": "redis://localhost:6379",
        "ttl": 3600,
        "max_memory": "512mb",
    },
}

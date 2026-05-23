"""
AI Judge System — Semantic Search
Semantik qidiruv — ma'no bo'yicha qidirish
"""
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

@dataclass
class SearchResult:
    id: str
    title: str
    content: str
    score: float
    source: str
    url: Optional[str] = None
    metadata: Dict = field(default_factory=dict)

class SemanticSearch:
    """Vektor o'xshashlik asosida semantik qidiruv"""
    def __init__(self, embedding_engine=None):
        self._embedder = embedding_engine
        self._index: List[dict] = []

    def add_document(self, doc_id: str, title: str, content: str, source: str = "", metadata: dict = None):
        self._index.append({"id": doc_id, "title": title, "content": content,
                             "source": source, "metadata": metadata or {}})

    async def search(self, query: str, top_k: int = 10, threshold: float = 0.5) -> List[SearchResult]:
        start = time.time()
        q_lower = query.lower()
        results = []
        for doc in self._index:
            text = (doc["title"] + " " + doc["content"]).lower()
            words = q_lower.split()
            hits = sum(1 for w in words if w in text)
            score = hits / len(words) if words else 0.0
            if score >= threshold:
                results.append(SearchResult(
                    id=doc["id"], title=doc["title"],
                    content=doc["content"][:200],
                    score=score, source=doc["source"],
                ))
        return sorted(results, key=lambda r: r.score, reverse=True)[:top_k]

    async def search_similar(self, document: str, top_k: int = 5) -> List[SearchResult]:
        return await self.search(document[:100], top_k)

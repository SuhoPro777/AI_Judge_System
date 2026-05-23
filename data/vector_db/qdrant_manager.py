"""
AI Judge System — Qdrant Vector Database Manager
Semantik qidiruv uchun vektor bazasini boshqarish
"""
import time, uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

@dataclass
class VectorRecord:
    id:       str
    vector:   List[float]
    payload:  Dict
    score:    float = 0.0

@dataclass
class SearchResult:
    records:     List[VectorRecord]
    total_found: int
    duration_ms: float

class QdrantManager:
    """
    Qdrant vector DB bilan ishlash.
    Semantic search, evidence indexing uchun.
    """
    def __init__(self, url: str = "http://localhost:6333", collection: str = "ai_judge"):
        self.url        = url
        self.collection = collection
        self._client    = None  # Real: qdrant_client.QdrantClient(url)
        # In-memory fallback
        self._store: Dict[str, VectorRecord] = {}

    async def connect(self) -> bool:
        try:
            # Real: self._client = QdrantClient(url=self.url)
            return True
        except Exception:
            return False

    async def upsert(self, doc_id: str, vector: List[float], payload: dict) -> bool:
        rec = VectorRecord(id=doc_id, vector=vector, payload=payload)
        self._store[doc_id] = rec
        return True

    async def search(
        self,
        query_vector: List[float],
        top_k: int = 10,
        score_threshold: float = 0.5,
        filter_payload: dict = None,
    ) -> SearchResult:
        start = time.time()
        results = []

        for rec in self._store.values():
            score = self._cosine(query_vector, rec.vector)
            if score >= score_threshold:
                if filter_payload:
                    match = all(rec.payload.get(k) == v for k, v in filter_payload.items())
                    if not match:
                        continue
                results.append(VectorRecord(
                    id=rec.id, vector=[], payload=rec.payload, score=score
                ))

        results.sort(key=lambda r: r.score, reverse=True)

        return SearchResult(
            records=results[:top_k],
            total_found=len(results),
            duration_ms=(time.time() - start) * 1000,
        )

    async def delete(self, doc_id: str) -> bool:
        return self._store.pop(doc_id, None) is not None

    async def count(self) -> int:
        return len(self._store)

    def _cosine(self, a: List[float], b: List[float]) -> float:
        if not a or not b or len(a) != len(b):
            return 0.0
        dot  = sum(x*y for x,y in zip(a,b))
        n1   = sum(x*x for x in a)**0.5
        n2   = sum(y*y for y in b)**0.5
        return dot/(n1*n2) if n1 and n2 else 0.0

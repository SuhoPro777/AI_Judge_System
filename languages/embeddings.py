"""
AI Judge System — Embeddings
Matnni vektorga aylantirish (semantic search uchun)
"""

import asyncio
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional
import hashlib


@dataclass
class EmbeddingResult:
    text:       str
    vector:     List[float]
    model:      str
    dim:        int
    duration_ms: float = 0.0

    def to_dict(self) -> dict:
        return {"dim": self.dim, "model": self.model, "duration_ms": self.duration_ms}


class EmbeddingEngine:
    """
    Matnlarni semantik vektorlarga aylantirish.
    OpenAI text-embedding-3-large yoki mahalliy model.
    """

    def __init__(
        self,
        model:   str = "text-embedding-3-large",
        dim:     int = 3072,
        cache:   bool = True,
    ):
        self.model    = model
        self.dim      = dim
        self._use_cache = cache
        self._cache: Dict[str, List[float]] = {}
        self._client  = None  # openai.AsyncOpenAI()

    async def embed(self, text: str) -> EmbeddingResult:
        start = time.time()
        key   = hashlib.md5(text.encode()).hexdigest()

        if self._use_cache and key in self._cache:
            return EmbeddingResult(
                text=text, vector=self._cache[key],
                model=self.model, dim=self.dim, duration_ms=0.1,
            )

        # Real tizimda: OpenAI embedding API
        # response = await self._client.embeddings.create(input=text, model=self.model)
        # vector = response.data[0].embedding

        # Demo: deterministik pseudo-vektor
        seed   = sum(ord(c) for c in text)
        vector = [(seed * (i + 1) % 100) / 100.0 for i in range(self.dim)]

        if self._use_cache:
            self._cache[key] = vector

        return EmbeddingResult(
            text=text, vector=vector, model=self.model,
            dim=self.dim, duration_ms=(time.time() - start) * 1000,
        )

    async def embed_batch(self, texts: List[str]) -> List[EmbeddingResult]:
        return await asyncio.gather(*[self.embed(t) for t in texts])

    def cosine_similarity(self, v1: List[float], v2: List[float]) -> float:
        if len(v1) != len(v2):
            return 0.0
        dot     = sum(a * b for a, b in zip(v1, v2))
        norm1   = sum(a * a for a in v1) ** 0.5
        norm2   = sum(b * b for b in v2) ** 0.5
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)

    async def similarity(self, text1: str, text2: str) -> float:
        e1, e2 = await asyncio.gather(self.embed(text1), self.embed(text2))
        return self.cosine_similarity(e1.vector, e2.vector)

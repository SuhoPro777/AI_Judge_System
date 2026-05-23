"""
AI Judge System — Fact Database
Tasdiqlangan faktlar va bilimlar bazasi
"""

import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class StoredFact:
    id:         str
    statement:  str
    category:   str              # legal | scientific | historical | common
    source:     str
    confidence: float            = 1.0
    verified:   bool             = False
    created_at: float            = field(default_factory=time.time)
    tags:       List[str]        = field(default_factory=list)
    references: List[str]        = field(default_factory=list)
    language:   str              = "uz"


class FactDatabase:
    """
    Tasdiqlangan faktlar bazasi.
    Huquqiy, ilmiy va umumiy bilimlarni saqlaydi.
    """

    def __init__(self):
        self._facts: Dict[str, StoredFact] = {}
        self._tag_index: Dict[str, List[str]] = {}
        self._load_base_facts()

    def _load_base_facts(self):
        base_facts = [
            StoredFact("f001", "O'zbekiston Respublikasi Konstitutsiyasi 1992-yil qabul qilingan",
                       "legal", "Konstitutsiya", 1.0, True, tags=["constitution", "uzbekistan"]),
            StoredFact("f002", "Jinoyat kodeksining 168-moddasi firibgarlikni tartibga soladi",
                       "legal", "JK", 1.0, True, tags=["criminal", "fraud"]),
            StoredFact("f003", "Dalillar zanjiriga rioya qilish kerak (chain of custody)",
                       "legal", "Huquqiy amaliyot", 1.0, True, tags=["evidence", "procedure"]),
            StoredFact("f004", "Aybsizlik prezumpsiyasi — hamma aybsiz deb hisoblanadi",
                       "legal", "Huquqiy prinsiplar", 1.0, True, tags=["principle", "rights"]),
        ]
        for fact in base_facts:
            self._facts[fact.id] = fact
            for tag in fact.tags:
                self._tag_index.setdefault(tag, []).append(fact.id)

    def add_fact(
        self,
        statement:  str,
        category:   str,
        source:     str,
        confidence: float       = 0.9,
        tags:       List[str]   = None,
        language:   str         = "uz",
    ) -> StoredFact:
        fact = StoredFact(
            id         = str(uuid.uuid4()),
            statement  = statement,
            category   = category,
            source     = source,
            confidence = confidence,
            tags       = tags or [],
            language   = language,
        )
        self._facts[fact.id] = fact
        for tag in fact.tags:
            self._tag_index.setdefault(tag, []).append(fact.id)
        return fact

    def search(self, query: str, tags: List[str] = None, limit: int = 10) -> List[StoredFact]:
        results = []
        q_lower = query.lower()

        for fact in self._facts.values():
            # Tag filter
            if tags and not any(t in fact.tags for t in tags):
                continue
            # Matn qidirish
            if q_lower in fact.statement.lower():
                results.append(fact)

        return sorted(results, key=lambda f: f.confidence, reverse=True)[:limit]

    def search_by_tags(self, tags: List[str]) -> List[StoredFact]:
        ids: set = set()
        for tag in tags:
            ids.update(self._tag_index.get(tag, []))
        return [self._facts[i] for i in ids if i in self._facts]

    def get(self, fact_id: str) -> Optional[StoredFact]:
        return self._facts.get(fact_id)

    def verify(self, fact_id: str) -> bool:
        fact = self._facts.get(fact_id)
        if fact:
            fact.verified = True
            return True
        return False

    def stats(self) -> dict:
        cats: Dict[str, int] = {}
        for f in self._facts.values():
            cats[f.category] = cats.get(f.category, 0) + 1
        return {
            "total":      len(self._facts),
            "verified":   sum(1 for f in self._facts.values() if f.verified),
            "categories": cats,
        }

"""
AI Judge System — Named Entity Recognition
Matndan shaxs, joy, tashkilot nomlarini ajratish
"""
import re, time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

@dataclass
class Entity:
    text: str
    label: str       # PER | ORG | LOC | DATE | MONEY | LAW
    start: int
    end: int
    confidence: float

@dataclass
class NERResult:
    text: str
    entities: List[Entity]
    by_type: Dict[str, List[str]]
    duration_ms: float

PATTERNS: Dict[str, str] = {
    "DATE":   r'\b\d{1,2}[./]\d{1,2}[./]\d{2,4}\b|\b\d{4}-\d{2}-\d{2}\b',
    "MONEY":  r'\b\d[\d\s]*(?:so\'m|rubl|dollar|USD|UZS|RUB)\b',
    "PHONE":  r'\b[\+]?\d[\d\s\-]{8,14}\b',
    "IP":     r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
    "EMAIL":  r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z]{2,}\b',
}

class NERModel:
    """Nomli varliqlarni aniqlash"""

    PERSON_SUFFIXES = ["ov", "ev", "ova", "eva", "off", "eff",
                       "ovich", "evich", "ovna", "evna"]

    def __init__(self):
        self._model = None  # Real: spaCy yoki HuggingFace NER

    async def extract(self, text: str) -> NERResult:
        start    = time.time()
        entities = []

        # Regex asosida aniqlash
        for label, pattern in PATTERNS.items():
            for m in re.finditer(pattern, text, re.IGNORECASE):
                entities.append(Entity(
                    text=m.group(), label=label,
                    start=m.start(), end=m.end(), confidence=0.90,
                ))

        # Soddalashtirilgan shaxs ismi aniqlash
        words = text.split()
        for i, word in enumerate(words):
            if len(word) > 4 and word[0].isupper():
                low = word.lower()
                if any(low.endswith(s) for s in self.PERSON_SUFFIXES):
                    entities.append(Entity(
                        text=word, label="PER",
                        start=text.find(word), end=text.find(word)+len(word),
                        confidence=0.75,
                    ))

        # by_type indeksi
        by_type: Dict[str, List[str]] = {}
        for ent in entities:
            by_type.setdefault(ent.label, []).append(ent.text)

        return NERResult(
            text=text[:200], entities=entities, by_type=by_type,
            duration_ms=(time.time() - start) * 1000,
        )

    async def extract_persons(self, text: str) -> List[str]:
        result = await self.extract(text)
        return result.by_type.get("PER", [])

    async def extract_locations(self, text: str) -> List[str]:
        result = await self.extract(text)
        return result.by_type.get("LOC", [])

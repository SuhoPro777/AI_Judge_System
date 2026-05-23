"""
AI Judge System — Legal Text Classifier
Huquqiy matnlarni avtomatik tasniflash
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional
import time

@dataclass
class ClassificationResult:
    text: str
    label: str
    confidence: float
    alternatives: List[Dict] = field(default_factory=list)
    duration_ms: float = 0.0

LEGAL_CATEGORIES = {
    "criminal":       "Jinoyat huquqi",
    "civil":          "Fuqarolik huquqi",
    "administrative": "Ma'muriy huquq",
    "constitutional": "Konstitutsiyaviy huquq",
    "commercial":     "Tijorat huquqi",
    "labor":          "Mehnat huquqi",
    "family":         "Oila huquqi",
    "cyber":          "Kiberjinoyat",
    "financial":      "Moliyaviy jinoyat",
    "other":          "Boshqa",
}

KEYWORDS: Dict[str, List[str]] = {
    "criminal":   ["jinoyat", "o'g'irlik", "qamoq", "jazo", "aybdor", "qotillik", "crime", "murder"],
    "civil":      ["shartnoma", "mulk", "zarar", "kompensatsiya", "contract", "property"],
    "cyber":      ["hacking", "malware", "kiberjinoyat", "kompyuter", "ruxsatsiz kirish", "data breach"],
    "financial":  ["pul yuvish", "firibgarlik", "soliq", "money laundering", "fraud", "embezzlement"],
    "labor":      ["mehnat", "ish haqi", "ishdan bo'shatish", "employment", "salary"],
    "family":     ["ajrashish", "nikoh", "bola", "divorce", "custody", "marriage"],
}

class LegalClassifier:
    """Huquqiy matnlarni kategoriyaga ajratish"""

    def __init__(self, model_name: str = "nlpaueb/legal-bert-base-uncased"):
        self.model_name = model_name
        self._model = None  # Real: transformers pipeline

    async def classify(self, text: str) -> ClassificationResult:
        start = time.time()
        text_lower = text.lower()
        scores: Dict[str, float] = {}

        for cat, kws in KEYWORDS.items():
            hits = sum(1 for kw in kws if kw in text_lower)
            if hits:
                scores[cat] = hits / len(kws)

        if not scores:
            label = "other"
            conf  = 0.4
        else:
            label = max(scores, key=scores.get)
            conf  = min(0.95, scores[label] * 2 + 0.4)

        alts = [
            {"label": k, "confidence": round(v, 3)}
            for k, v in sorted(scores.items(), key=lambda x: x[1], reverse=True)
            if k != label
        ][:3]

        return ClassificationResult(
            text=text[:100], label=label,
            confidence=round(conf, 3), alternatives=alts,
            duration_ms=(time.time() - start) * 1000,
        )

    async def classify_batch(self, texts: List[str]) -> List[ClassificationResult]:
        import asyncio
        return await asyncio.gather(*[self.classify(t) for t in texts])

    def get_categories(self) -> Dict[str, str]:
        return LEGAL_CATEGORIES

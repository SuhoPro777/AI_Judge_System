"""
AI Judge System — Keyword Detector
Audio va matndagi muhim so'zlarni aniqlash
"""

import re
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class KeywordMatch:
    keyword:   str
    category:  str
    timestamp: Optional[float] = None   # Audio uchun
    position:  Optional[int]   = None   # Matn uchun
    context:   str             = ""
    confidence: float          = 1.0


@dataclass
class KeywordDetectionResult:
    matches:      List[KeywordMatch]
    categories:   Dict[str, int]
    alert_level:  str              # low | medium | high | critical
    duration_ms:  float

    def to_dict(self) -> dict:
        return {
            "total_matches": len(self.matches),
            "categories":    self.categories,
            "alert_level":   self.alert_level,
            "matches":       [{"keyword": m.keyword, "category": m.category,
                               "context": m.context[:50]} for m in self.matches[:10]],
        }


class KeywordDetector:
    """
    Muhim kalit so'zlarni aniqlash.
    Tahdidlar, jinoyat rejalari, qurol so'zlari va boshqalar.
    """

    KEYWORD_CATEGORIES = {
        "threat":    ["o'ldiraman", "shikast", "qasosim", "ko'rasan", "kill", "hurt",
                      "убью", "уничтожу", "угроза"],
        "crime":     ["pul yuvish", "giyohvand", "qurol", "o'g'irlik", "qochish",
                      "отмыть", "наркотик", "оружие", "побег"],
        "cyber":     ["hack", "exploit", "malware", "phishing", "ddos", "ransomware",
                      "parol", "kirish", "взлом"],
        "fraud":     ["firibgarlik", "soxta", "fake", "aldash", "мошенничество", "подделка"],
        "sensitive": ["sud", "tergovchi", "dalil", "advokat", "guvoh", "суд", "следствие"],
    }

    ALERT_THRESHOLDS = {
        "low":      1,
        "medium":   3,
        "high":     6,
        "critical": 10,
    }

    def __init__(self, custom_keywords: Dict[str, List[str]] = None):
        self._keywords = dict(self.KEYWORD_CATEGORIES)
        if custom_keywords:
            self._keywords.update(custom_keywords)

        # Tezlik uchun flat indeks
        self._flat: Dict[str, str] = {}
        for cat, words in self._keywords.items():
            for w in words:
                self._flat[w.lower()] = cat

    def detect_in_text(self, text: str) -> KeywordDetectionResult:
        start     = time.time()
        text_lower = text.lower()
        matches   = []

        for keyword, category in self._flat.items():
            for m in re.finditer(re.escape(keyword), text_lower):
                start_pos = max(0, m.start() - 30)
                end_pos   = min(len(text), m.end() + 30)
                context   = text[start_pos:end_pos]
                matches.append(KeywordMatch(
                    keyword  = keyword,
                    category = category,
                    position = m.start(),
                    context  = context,
                ))

        categories: Dict[str, int] = {}
        for match in matches:
            categories[match.category] = categories.get(match.category, 0) + 1

        alert_level = self._compute_alert(len(matches), categories)

        return KeywordDetectionResult(
            matches     = matches,
            categories  = categories,
            alert_level = alert_level,
            duration_ms = (time.time() - start) * 1000,
        )

    def detect_in_transcript(
        self,
        segments: List[Dict],    # [{"text": "...", "start": 0.0, "end": 2.5}]
    ) -> KeywordDetectionResult:
        all_matches = []
        for seg in segments:
            text_lower = seg.get("text", "").lower()
            for keyword, category in self._flat.items():
                if keyword in text_lower:
                    all_matches.append(KeywordMatch(
                        keyword   = keyword,
                        category  = category,
                        timestamp = seg.get("start"),
                        context   = seg.get("text", "")[:80],
                    ))

        categories: Dict[str, int] = {}
        for m in all_matches:
            categories[m.category] = categories.get(m.category, 0) + 1

        return KeywordDetectionResult(
            matches     = all_matches,
            categories  = categories,
            alert_level = self._compute_alert(len(all_matches), categories),
            duration_ms = 0.0,
        )

    def _compute_alert(self, total: int, categories: Dict[str, int]) -> str:
        # Threat kategoriyasi bor bo'lsa avtomatik high
        if categories.get("threat", 0) > 0:
            return "critical" if total >= 3 else "high"
        if total >= self.ALERT_THRESHOLDS["critical"]:
            return "critical"
        if total >= self.ALERT_THRESHOLDS["high"]:
            return "high"
        if total >= self.ALERT_THRESHOLDS["medium"]:
            return "medium"
        if total >= self.ALERT_THRESHOLDS["low"]:
            return "low"
        return "none"

    def add_keywords(self, category: str, words: List[str]):
        self._keywords.setdefault(category, []).extend(words)
        for w in words:
            self._flat[w.lower()] = category

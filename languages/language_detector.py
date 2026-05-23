"""
AI Judge System — Language Detector
Matn tilini avtomatik aniqlash
"""

import re
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class DetectionResult:
    language:     str
    confidence:   float
    alternatives: List[Tuple[str, float]] = field(default_factory=list)
    duration_ms:  float = 0.0
    script:       str   = "latin"    # latin | cyrillic | arabic | chinese | ...


class LanguageDetector:
    """
    Matn tilini aniqlash.
    Heuristik + ML model kombinatsiyasi.
    """

    # Unicode bloklar bo'yicha skript aniqlash
    SCRIPT_RANGES = {
        "cyrillic": (0x0400, 0x04FF),
        "arabic":   (0x0600, 0x06FF),
        "chinese":  (0x4E00, 0x9FFF),
        "korean":   (0xAC00, 0xD7AF),
        "japanese": (0x3040, 0x30FF),
        "devanagari": (0x0900, 0x097F),
    }

    # O'zbek tilining xarakterli belgilari
    UZ_LATIN_MARKERS  = ["cha", "chi", "ish", "lar", "ning", "dan", "ga", "ni", "da", "bilan"]
    UZ_CYRILLIC_MARKERS = ["чи", "иш", "лар", "нинг", "дан", "га", "ни", "да", "билан"]
    RU_MARKERS        = ["что", "как", "это", "для", "при", "над", "под", "без"]

    def __init__(self):
        self._cache: Dict[str, DetectionResult] = {}

    def detect(self, text: str) -> DetectionResult:
        start     = time.time()
        key       = text[:100]
        if key in self._cache:
            return self._cache[key]

        text_lower = text.lower().strip()

        # Skriptni aniqlash
        script = self._detect_script(text)

        # Til aniqlash
        lang, conf, alts = self._detect_language(text_lower, script)

        result = DetectionResult(
            language     = lang,
            confidence   = conf,
            alternatives = alts,
            duration_ms  = (time.time() - start) * 1000,
            script       = script,
        )
        self._cache[key] = result
        return result

    def _detect_script(self, text: str) -> str:
        counts: Dict[str, int] = {"latin": 0}
        for char in text:
            cp = ord(char)
            matched = False
            for script, (lo, hi) in self.SCRIPT_RANGES.items():
                if lo <= cp <= hi:
                    counts[script] = counts.get(script, 0) + 1
                    matched = True
                    break
            if not matched and char.isalpha():
                counts["latin"] += 1

        if not counts:
            return "latin"
        return max(counts, key=counts.get)

    def _detect_language(
        self,
        text:   str,
        script: str,
    ) -> Tuple[str, float, List[Tuple[str, float]]]:
        scores: Dict[str, float] = {}

        if script == "cyrillic":
            # O'zbek yoki Rus
            ru_hits = sum(1 for m in self.RU_MARKERS if m in text)
            uz_hits = sum(1 for m in self.UZ_CYRILLIC_MARKERS if m in text)
            scores["ru"] = ru_hits * 0.15
            scores["uz"] = uz_hits * 0.15 + 0.3
            scores["kk"] = 0.1
        elif script == "arabic":
            scores["ar"] = 0.7
            scores["fa"] = 0.2
            scores["ur"] = 0.1
        elif script == "chinese":
            scores["zh"] = 0.9
        elif script == "korean":
            scores["ko"] = 0.95
        elif script == "japanese":
            scores["ja"] = 0.95
        else:
            # Latin
            uz_hits = sum(1 for m in self.UZ_LATIN_MARKERS if m in text)
            scores["uz"] = uz_hits * 0.12 + 0.2
            scores["en"] = 0.35
            scores["de"] = 0.15
            scores["fr"] = 0.15
            scores["tr"] = 0.15

        if not scores:
            return "en", 0.5, []

        total  = sum(scores.values()) or 1.0
        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        best_lang, best_raw = sorted_scores[0]
        confidence = min(best_raw / total * 1.5, 0.99)

        alts = [(lang, round(s / total, 3)) for lang, s in sorted_scores[1:4]]
        return best_lang, round(confidence, 3), alts

    async def detect_async(self, text: str) -> DetectionResult:
        return self.detect(text)

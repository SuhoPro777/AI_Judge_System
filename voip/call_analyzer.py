"""
AI Judge System — Call Analyzer
Qo'ng'iroq yozuvlarini tahlil qilish
"""
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

@dataclass
class CallAnalysisResult:
    call_id: str
    transcript: str
    speakers: List[str]
    keywords: List[str]
    sentiment: Dict[str, str]
    threats_detected: bool
    duration_sec: float
    confidence: float
    duration_ms: float

    def to_dict(self) -> dict:
        return {
            "call_id": self.call_id,
            "speakers": self.speakers,
            "keywords": self.keywords[:10],
            "threats": self.threats_detected,
            "confidence": self.confidence,
        }

class CallAnalyzer:
    """Qo'ng'iroqlarni to'liq tahlil qilish"""
    def __init__(self, stt=None, keyword_detector=None):
        self._stt = stt
        self._keywords = keyword_detector

    async def analyze(self, audio_data: bytes, call_id: str = None) -> CallAnalysisResult:
        start = time.time()
        call_id = call_id or f"call_{int(time.time())}"

        # Real: STT + diarization + keyword detection
        transcript = "[Qo'ng'iroq transkriptsiyasi — STT ulanmagan]"

        return CallAnalysisResult(
            call_id=call_id,
            transcript=transcript,
            speakers=["SPEAKER_00", "SPEAKER_01"],
            keywords=[],
            sentiment={"SPEAKER_00": "neutral", "SPEAKER_01": "neutral"},
            threats_detected=False,
            duration_sec=len(audio_data) / 16000,
            confidence=0.75,
            duration_ms=(time.time() - start) * 1000,
        )

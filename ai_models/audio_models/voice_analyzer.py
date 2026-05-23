"""
AI Judge System — Voice Analyzer
Ovoz tahlili: yolg'on aniqlash, stress, his-tuyg'u
"""
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

@dataclass
class VoiceFeatures:
    """Ovoz xususiyatlari"""
    pitch_mean:    float   # O'rtacha ovoz balandligi (Hz)
    pitch_std:     float   # O'zgaruvchanlik
    energy_mean:   float   # O'rtacha energiya
    speech_rate:   float   # So'z/daqiqa
    pause_count:   int     # Pauza soni
    pause_avg_ms:  float   # O'rtacha pauza davomiyligi
    jitter:        float   # Ovoz titrashi
    shimmer:       float   # Amplituda o'zgarishi
    hnr:           float   # Harmonics-to-noise ratio

@dataclass
class VoiceAnalysisResult:
    features: VoiceFeatures
    emotion: str
    stress: float          # 0.0-1.0
    deception_score: float # 0.0-1.0
    confidence: float
    indicators: List[str]
    duration_ms: float

    def to_dict(self) -> dict:
        return {
            "emotion":          self.emotion,
            "stress":           round(self.stress, 3),
            "deception_score":  round(self.deception_score, 3),
            "confidence":       round(self.confidence, 3),
            "indicators":       self.indicators,
        }

class VoiceAnalyzer:
    """
    Ovoz tahlili asosida psixologik holat baholash.
    
    Deception indicators:
    - Yuqori pitch o'zgaruvchanligi
    - Ko'p pauza
    - Past HNR (ovoz buzilishi)
    - Sekin nutq tezligi
    """

    EMOTION_THRESHOLDS = {
        "anger":   {"pitch_mean": 200, "energy": 0.8},
        "fear":    {"pitch_mean": 220, "jitter": 0.05},
        "sadness": {"pitch_mean": 100, "energy": 0.3},
        "neutral": {"pitch_mean": 140, "energy": 0.5},
    }

    def __init__(self):
        self._model = None  # Real: librosa + pyworld + speech_emotion models

    async def analyze(self, audio_data: bytes, sample_rate: int = 16000) -> VoiceAnalysisResult:
        start = time.time()

        # Real tizimda librosa bilan hisoblash:
        # y, sr = librosa.load(io.BytesIO(audio_data), sr=sample_rate)
        # pitch, mag = librosa.piptrack(y=y, sr=sr)
        # rms = librosa.feature.rms(y=y)

        # Demo features
        features = VoiceFeatures(
            pitch_mean=148.0, pitch_std=22.0,
            energy_mean=0.52, speech_rate=135.0,
            pause_count=4, pause_avg_ms=380.0,
            jitter=0.018, shimmer=0.09, hnr=18.5,
        )

        stress, emotion = self._classify_emotion(features)
        deception, indicators = self._check_deception(features)

        return VoiceAnalysisResult(
            features=features, emotion=emotion, stress=stress,
            deception_score=deception, confidence=0.76,
            indicators=indicators,
            duration_ms=(time.time() - start) * 1000,
        )

    def _classify_emotion(self, f: VoiceFeatures):
        stress = 0.0
        if f.pitch_std > 40: stress += 0.3
        if f.energy_mean > 0.7: stress += 0.2
        if f.pause_count > 8: stress += 0.2
        if f.jitter > 0.04: stress += 0.3

        stress = min(1.0, stress)
        if stress > 0.6: return stress, "anger"
        if f.pitch_mean > 180: return stress, "fear"
        if f.energy_mean < 0.3: return stress, "sadness"
        return stress, "neutral"

    def _check_deception(self, f: VoiceFeatures):
        score = 0.0
        indicators = []

        if f.pitch_std > 35:
            score += 0.25
            indicators.append("Ovoz balandligi o'zgaruvchan")
        if f.pause_count > 6:
            score += 0.20
            indicators.append("Ko'p sonli pauza")
        if f.jitter > 0.03:
            score += 0.20
            indicators.append("Ovoz titrashi aniqlandi")
        if f.hnr < 12:
            score += 0.20
            indicators.append("Past ovoz sifati")
        if f.speech_rate < 100:
            score += 0.15
            indicators.append("Sekin nutq tezligi")

        return min(1.0, score), indicators

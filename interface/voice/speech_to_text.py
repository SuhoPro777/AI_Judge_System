"""
AI Judge System — Speech to Text
Ovozli xabarlarni matnga aylantirish (Whisper asosida)
"""

import asyncio
import io
import time
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TranscriptionResult:
    text:        str
    language:    str
    confidence:  float
    duration_sec: float
    segments:    list = field(default_factory=list)
    duration_ms: float = 0.0

    def to_dict(self) -> dict:
        return {
            "text":         self.text,
            "language":     self.language,
            "confidence":   self.confidence,
            "duration_sec": self.duration_sec,
            "segments":     self.segments,
        }


class SpeechToText:
    """
    Audio fayllarni matnga aylantirish.
    OpenAI Whisper modeli ishlatiladi.
    """

    SUPPORTED_FORMATS = [".mp3", ".wav", ".ogg", ".m4a", ".flac", ".webm"]

    def __init__(self, model: str = "whisper-1", default_language: str = None):
        self.model            = model
        self.default_language = default_language
        self._client          = None   # openai.AsyncOpenAI() — real tizimda

    async def transcribe(
        self,
        audio_data:  bytes,
        language:    Optional[str] = None,
        prompt:      Optional[str] = None,    # Huquqiy atamalar uchun hint
    ) -> TranscriptionResult:
        start = time.time()
        lang  = language or self.default_language

        # Real tizimda: Whisper API chaqiruvi
        # response = await self._client.audio.transcriptions.create(
        #     model    = self.model,
        #     file     = ("audio.wav", audio_data, "audio/wav"),
        #     language = lang,
        #     prompt   = prompt or "Huquqiy, sud, jinoyat, dalil",
        # )
        # text = response.text

        # Demo natija
        text = "[Audio transkriptsiyasi — Whisper API ulanmagan]"

        return TranscriptionResult(
            text         = text,
            language     = lang or "uz",
            confidence   = 0.92,
            duration_sec = len(audio_data) / 16000,  # 16kHz taxminiy
            duration_ms  = (time.time() - start) * 1000,
        )

    async def transcribe_file(self, file_path: str, **kwargs) -> TranscriptionResult:
        with open(file_path, "rb") as f:
            data = f.read()
        return await self.transcribe(data, **kwargs)

    async def detect_language(self, audio_data: bytes) -> str:
        """Audio tilini aniqlash"""
        # Whisper modelining language detection imkoniyati ishlatiladi
        return self.default_language or "uz"

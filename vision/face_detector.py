"""
AI Judge System — Face Detector
Yuz aniqlash va taqqoslash
"""

import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class FaceMatch:
    person_id:   str
    similarity:  float
    confidence:  float
    source:      str


@dataclass
class DetectedFace:
    face_id:     str
    bbox:        List[float]       # [x, y, w, h] — 0-1 oralig'ida
    confidence:  float
    embedding:   Optional[List[float]] = None
    attributes:  Dict                  = field(default_factory=dict)
    matches:     List[FaceMatch]       = field(default_factory=list)


class FaceDetector:
    """
    Yuz aniqlash va shaxsni identifikatsiya qilish.
    DeepFace / InsightFace / face_recognition kutubxonasi ishlatiladi.
    """

    def __init__(self, model: str = "insightface", threshold: float = 0.6):
        self.model      = model
        self.threshold  = threshold
        self._database: Dict[str, List[float]] = {}   # person_id → embedding

    async def detect(self, image_data: bytes) -> List[DetectedFace]:
        """Rasmdagi barcha yuzlarni aniqlash"""
        # Real tizimda: face_recognition yoki InsightFace
        # import face_recognition
        # img = face_recognition.load_image_file(io.BytesIO(image_data))
        # locations = face_recognition.face_locations(img)
        # encodings = face_recognition.face_encodings(img, locations)

        # Demo
        return [
            DetectedFace(
                face_id    = str(uuid.uuid4()),
                bbox       = [0.2, 0.1, 0.3, 0.5],
                confidence = 0.93,
                attributes = {"age_estimate": "25-35", "gender": "aniqlanmadi"},
            )
        ]

    async def identify(self, image_data: bytes) -> List[Tuple[DetectedFace, List[FaceMatch]]]:
        """Yuzni ma'lumotlar bazasidagi shaxslar bilan solishtirish"""
        faces   = await self.detect(image_data)
        results = []
        for face in faces:
            matches = self._find_matches(face)
            results.append((face, matches))
        return results

    def enroll(self, person_id: str, embedding: List[float]):
        """Yangi shaxsni ma'lumotlar bazasiga qo'shish"""
        self._database[person_id] = embedding

    def _find_matches(self, face: DetectedFace) -> List[FaceMatch]:
        """Embedding asosida o'xshash yuzlarni topish"""
        if not face.embedding or not self._database:
            return []
        matches = []
        for pid, emb in self._database.items():
            sim = self._cosine_sim(face.embedding, emb)
            if sim >= self.threshold:
                matches.append(FaceMatch(pid, sim, sim * 0.95, "database"))
        return sorted(matches, key=lambda m: m.similarity, reverse=True)

    def _cosine_sim(self, a: List[float], b: List[float]) -> float:
        dot   = sum(x * y for x, y in zip(a, b))
        n1    = sum(x * x for x in a) ** 0.5
        n2    = sum(y * y for y in b) ** 0.5
        return dot / (n1 * n2) if n1 and n2 else 0.0

    async def verify(self, img1: bytes, img2: bytes) -> dict:
        """Ikki rasmdagi yuz bir xilmi?"""
        # Demo
        return {"same_person": False, "similarity": 0.42, "confidence": 0.88}

    async def estimate_age(self, image_data: bytes) -> dict:
        """Yoshni taxminlash"""
        return {"min": 25, "max": 35, "confidence": 0.70}

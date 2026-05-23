"""
AI Judge System — Object Detection
Rasmlarda ob'ektlarni aniqlash (YOLO/DETR)
"""

import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class DetectedObject:
    label:      str
    confidence: float
    bbox:       List[float]      # [x1, y1, x2, y2] — normallanган
    category:   str              # weapon | person | vehicle | document | ...
    attributes: Dict             = field(default_factory=dict)


@dataclass
class ObjectDetectionResult:
    image_id:   str
    objects:    List[DetectedObject]
    categories: Dict[str, int]   # Kategoriya → son
    has_weapons:  bool
    has_persons:  bool
    confidence: float
    duration_ms: float

    def to_dict(self) -> dict:
        return {
            "image_id":    self.image_id,
            "objects":     [{"label": o.label, "confidence": o.confidence, "category": o.category}
                            for o in self.objects],
            "categories":  self.categories,
            "has_weapons": self.has_weapons,
            "has_persons": self.has_persons,
            "confidence":  self.confidence,
        }


class ObjectDetector:
    """
    Ob'ektlarni aniqlash.
    YOLOv8 yoki Detectron2 modeli ishlatiladi.

    Jinoyat ishlarida muhim:
    - Qurollar, pichoqlar
    - Transport vositalari
    - Shaxslar va ularning harakati
    - Hujjatlar va buyumlar
    """

    LEGAL_CATEGORIES = {
        "weapon":    ["gun", "knife", "pistol", "rifle", "weapon"],
        "vehicle":   ["car", "truck", "motorcycle", "bus"],
        "person":    ["person", "man", "woman", "child"],
        "document":  ["passport", "document", "id_card", "paper"],
        "electronic":["phone", "laptop", "computer", "camera"],
        "money":     ["money", "cash", "banknote", "currency"],
    }

    def __init__(self, model: str = "yolov8x", confidence_threshold: float = 0.5):
        self.model     = model
        self.threshold = confidence_threshold

    async def detect(
        self,
        image_data: bytes,
        image_id:   str   = None,
        classes:    List[str] = None,    # None = barcha sinflar
    ) -> ObjectDetectionResult:
        start    = time.time()
        image_id = image_id or str(uuid.uuid4())

        # Real tizimda: YOLOv8 ishlatiladi
        # from ultralytics import YOLO
        # model = YOLO("yolov8x.pt")
        # results = model(image_data)

        # Demo natija
        objects = [
            DetectedObject("person", 0.94, [0.1, 0.1, 0.4, 0.9], "person"),
            DetectedObject("car",    0.87, [0.5, 0.3, 0.9, 0.8], "vehicle"),
        ]

        if classes:
            objects = [o for o in objects if o.label in classes or o.category in classes]

        categories: Dict[str, int] = {}
        for obj in objects:
            categories[obj.category] = categories.get(obj.category, 0) + 1

        return ObjectDetectionResult(
            image_id    = image_id,
            objects     = objects,
            categories  = categories,
            has_weapons = categories.get("weapon", 0) > 0,
            has_persons = categories.get("person", 0) > 0,
            confidence  = sum(o.confidence for o in objects) / len(objects) if objects else 0,
            duration_ms = (time.time() - start) * 1000,
        )

    def categorize(self, label: str) -> str:
        label_lower = label.lower()
        for cat, keywords in self.LEGAL_CATEGORIES.items():
            if any(kw in label_lower for kw in keywords):
                return cat
        return "other"

    async def detect_weapons(self, image_data: bytes) -> List[DetectedObject]:
        result = await self.detect(image_data)
        return [o for o in result.objects if o.category == "weapon"]

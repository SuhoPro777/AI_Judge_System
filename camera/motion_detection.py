"""AI Judge System — Motion Detection"""
import time
from dataclasses import dataclass, field
from typing import List, Tuple, Optional

@dataclass
class MotionEvent:
    camera_id: str
    timestamp: float
    bbox: Tuple[float,float,float,float]  # x,y,w,h normalised
    intensity: float  # 0-1
    duration_sec: float = 0.0

class MotionDetector:
    """Harakatni aniqlash"""
    def __init__(self, threshold: float = 0.05):
        self.threshold = threshold

    async def detect(self, frame1: bytes, frame2: bytes, camera_id: str = "") -> Optional[MotionEvent]:
        # Real: cv2 frame differencing
        if not frame1 or not frame2:
            return None
        diff = abs(len(frame1) - len(frame2)) / max(len(frame1), 1)
        if diff < self.threshold:
            return None
        return MotionEvent(
            camera_id=camera_id, timestamp=time.time(),
            bbox=(0.1, 0.1, 0.5, 0.5), intensity=min(diff * 10, 1.0)
        )

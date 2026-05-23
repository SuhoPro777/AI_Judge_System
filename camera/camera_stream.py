"""
AI Judge System — Camera Stream
Ochiq kameralar va video oqimlarini boshqarish
"""
import asyncio, time, uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional, AsyncIterator

@dataclass
class CameraInfo:
    id: str
    name: str
    location: str
    stream_url: str
    active: bool = True
    resolution: str = "1920x1080"
    fps: int = 30
    lat: Optional[float] = None
    lon: Optional[float] = None
    metadata: Dict = field(default_factory=dict)

@dataclass
class Frame:
    camera_id: str
    timestamp: float
    data: Optional[bytes] = None
    width: int = 1920
    height: int = 1080

class CameraStream:
    """Kamera oqimlarini boshqarish va kadrlarni saqlash"""
    def __init__(self):
        self._cameras: Dict[str, CameraInfo] = {}
        self._buffers: Dict[str, List[Frame]] = {}

    def register(self, name: str, location: str, stream_url: str, **kwargs) -> CameraInfo:
        cam = CameraInfo(id=str(uuid.uuid4()), name=name, location=location,
                         stream_url=stream_url, **kwargs)
        self._cameras[cam.id] = cam
        return cam

    async def get_frame(self, camera_id: str) -> Optional[Frame]:
        cam = self._cameras.get(camera_id)
        if not cam or not cam.active:
            return None
        # Real: cv2.VideoCapture(cam.stream_url).read()
        return Frame(camera_id=camera_id, timestamp=time.time())

    async def get_frames_range(self, camera_id: str, start: float, end: float) -> List[Frame]:
        """Vaqt oralig'idagi kadrlarni olish"""
        buffered = self._buffers.get(camera_id, [])
        return [f for f in buffered if start <= f.timestamp <= end]

    def list_cameras(self, location: str = None) -> List[CameraInfo]:
        cams = list(self._cameras.values())
        if location:
            cams = [c for c in cams if location.lower() in c.location.lower()]
        return cams

    def get_nearby(self, lat: float, lon: float, radius_m: float = 500) -> List[CameraInfo]:
        """Berilgan koordinataga yaqin kameralar"""
        import math
        result = []
        for cam in self._cameras.values():
            if cam.lat is None or cam.lon is None:
                continue
            d = math.sqrt((cam.lat - lat)**2 + (cam.lon - lon)**2) * 111000
            if d <= radius_m:
                result.append(cam)
        return result

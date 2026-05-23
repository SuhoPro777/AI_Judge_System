"""
AI Judge System — Media API
Rasm, video, audio fayllarni yuklash va tahlil qilish
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from pydantic import BaseModel
from typing import List, Optional
import os
import uuid
import time
import hashlib
import mimetypes

router = APIRouter(prefix="/api/v1/media", tags=["media"])

UPLOAD_DIR   = "storage"
MAX_SIZE_MB  = 500
ALLOWED_MIME = {
    "image": ["image/jpeg", "image/png", "image/webp", "image/gif", "image/tiff"],
    "video": ["video/mp4", "video/avi", "video/mov", "video/mkv", "video/webm"],
    "audio": ["audio/mpeg", "audio/wav", "audio/ogg", "audio/m4a", "audio/flac"],
    "document": ["application/pdf", "text/plain", "application/msword"],
}

# ─── Modellar ─────────────────────────────────────────────────────────────────

class MediaInfo(BaseModel):
    id:          str
    filename:    str
    media_type:  str
    mime_type:   str
    size_bytes:  int
    sha256:      str
    path:        str
    uploaded_at: float
    case_id:     Optional[str] = None

class MediaAnalysisResult(BaseModel):
    media_id:   str
    media_type: str
    findings:   List[dict]
    confidence: float
    duration_ms: float

# ─── Yordamchi funksiyalar ────────────────────────────────────────────────────

def detect_media_type(mime: str) -> str:
    for mtype, mimes in ALLOWED_MIME.items():
        if mime in mimes:
            return mtype
    return "unknown"

def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def get_upload_path(media_type: str, filename: str) -> str:
    ext  = os.path.splitext(filename)[1]
    name = f"{uuid.uuid4().hex}{ext}"
    dirs = {"image": "images", "video": "videos", "audio": "audio", "document": "documents"}
    folder = dirs.get(media_type, "documents")
    return os.path.join(UPLOAD_DIR, folder, name)

# ─── Endpointlar ─────────────────────────────────────────────────────────────

@router.post("/upload", response_model=MediaInfo)
async def upload_media(
    file:    UploadFile = File(...),
    case_id: Optional[str] = Form(None),
):
    content   = await file.read()
    size_mb   = len(content) / (1024 * 1024)

    if size_mb > MAX_SIZE_MB:
        raise HTTPException(400, f"Fayl hajmi {MAX_SIZE_MB}MB dan oshmasligi kerak")

    mime       = file.content_type or mimetypes.guess_type(file.filename)[0] or "application/octet-stream"
    media_type = detect_media_type(mime)

    if media_type == "unknown":
        raise HTTPException(400, f"Qo'llab-quvvatlanmaydigan fayl turi: {mime}")

    path = get_upload_path(media_type, file.filename)
    os.makedirs(os.path.dirname(path), exist_ok=True)

    with open(path, "wb") as f:
        f.write(content)

    return MediaInfo(
        id          = uuid.uuid4().hex,
        filename    = file.filename,
        media_type  = media_type,
        mime_type   = mime,
        size_bytes  = len(content),
        sha256      = compute_sha256(content),
        path        = path,
        uploaded_at = time.time(),
        case_id     = case_id,
    )


@router.post("/analyze/{media_id}", response_model=MediaAnalysisResult)
async def analyze_media(media_id: str, analysis_type: str = "auto"):
    """Media faylni tahlil qilish (vision/audio modullari chaqiriladi)"""
    start = time.time()
    # Real tizimda vision.image_analysis yoki audio.speech_analysis chaqiriladi
    return MediaAnalysisResult(
        media_id    = media_id,
        media_type  = "image",
        findings    = [{"type": "object", "label": "Shaxs", "confidence": 0.91}],
        confidence  = 0.88,
        duration_ms = (time.time() - start) * 1000,
    )


@router.delete("/{media_id}")
async def delete_media(media_id: str):
    # Real tizimda DB dan ham o'chiriladi
    return {"deleted": True, "media_id": media_id}

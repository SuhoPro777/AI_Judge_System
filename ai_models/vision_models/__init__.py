"""
AI Judge System — Vision Models
Rasm va video tahlili uchun modellar
"""
MODEL_CONFIGS = {
    "object_detection": {
        "model": "yolov8x.pt",
        "framework": "ultralytics",
        "classes": 80,
        "input_size": 640,
    },
    "face_recognition": {
        "model": "insightface/buffalo_l",
        "framework": "insightface",
        "embedding_dim": 512,
    },
    "image_classification": {
        "model": "openai/clip-vit-large-patch14",
        "framework": "transformers",
    },
    "ocr": {
        "model": "tesseract",
        "languages": ["uzb", "rus", "eng", "ara"],
    },
    "deepfake_detector": {
        "model": "deepware-scanner",
        "threshold": 0.85,
    },
}

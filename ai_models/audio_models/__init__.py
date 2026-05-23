"""
AI Judge System — Audio Models
Audio tahlili uchun modellar
"""
MODEL_CONFIGS = {
    "speech_to_text": {
        "model": "openai/whisper-large-v3",
        "languages": ["uz", "ru", "en", "ar", "tr", "kk"],
        "task": "transcribe",
    },
    "speaker_id": {
        "model": "pyannote/speaker-diarization-3.1",
        "embedding_dim": 192,
    },
    "emotion": {
        "model": "speechbrain/emotion-recognition-wav2vec2-IEMOCAP",
        "classes": ["neutral", "anger", "fear", "happiness", "sadness", "surprise"],
    },
    "voice_activity": {
        "model": "pyannote/voice-activity-detection",
        "min_duration": 0.5,
    },
}

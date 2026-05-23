"""
AI Judge System — Reasoning Models
Huquqiy fikrlash uchun maxsus modellar
"""
MODEL_CONFIGS = {
    "legal_qa": {
        "model": "gpt-4o",
        "provider": "openai",
        "system": "Siz tajribali huquqshunos AI yordamchisisiz. O'zbek, Rus va Ingliz tillarida javob berasiz.",
        "temperature": 0.1,
        "max_tokens": 4096,
    },
    "verdict_generator": {
        "model": "claude-opus-4-6",
        "provider": "anthropic",
        "system": "Sud qarorlarini adolatli va qonuniy asosda tahlil qiling.",
        "temperature": 0.05,
        "max_tokens": 8192,
    },
    "legal_summarizer": {
        "model": "gpt-4o-mini",
        "provider": "openai",
        "system": "Huquqiy hujjatlarni qisqa va aniq xulosa qiling.",
        "temperature": 0.2,
        "max_tokens": 2048,
    },
}

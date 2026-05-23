# AI Judge System v1.2.0

Huquqiy ish tahlil qiluvchi AI tizimi — to'liq lokal, API siz ishlaydi.

## Tezkor ishga tushirish

```bash
# Grafik interfeys (asosiy)
python main.py

# yoki
python main.py gui

# Terminal demo
python main.py demo

# API server (FastAPI)
python main.py api

# Testlar
python main.py test
```

## Talablar

```bash
pip install -r requirements.txt
```

Python 3.8+ va `tkinter` (odatda Python bilan birga keladi).
Linux: `sudo apt install python3-tk`

## Loyiha tuzilmasi

```
AI_Judge_System/
├── main.py                       ← Kirish nuqtasi (python main.py)
├── gui.py                        ← Tkinter grafik interfeys
├── requirements.txt
│
├── core/
│   ├── engine.py                 ← CoreEngine
│   ├── local_chat_engine.py      ← Lokal AI chat (API siz!) ← YANGI
│   ├── reasoning_engine.py       ← Mantiqiy fikrlash
│   ├── decision_engine.py        ← Qaror qabul qilish (tuzatilgan)
│   ├── planning_engine.py
│   ├── memory_manager.py
│   └── config.py
│
├── law/                          ← Huquqiy modullar
├── evidence/                     ← Dalillar tahlili
└── ...
```

## Chat qobiliyatlari (lokal, API siz)

Savol-javob tabida quyidagi mavzularda javob beradi:

| Mavzu | Misol |
|-------|-------|
| Aybsizlik prezumpsiyasi | "Aybsizlik prezumpsiyasi nima?" |
| Dalillar | "Qanday dalillar kerak?" |
| Kiberjinoyat | "278-modda nima?" |
| O'g'irlik, firibgarlik | "Firibgarlik uchun jazo?" |
| Pora | "282-modda" |
| Qotillik | "97-modda" |
| Advokat | "Advokat huquqlari" |
| Hibsga olish | "Hibsga olish tartibi" |
| Apellyatsiya | "Apellyatsiya muddati?" |
| Ish konteksti | "Bu ishda kim ayblanmoqda?" |

## Tuzatilgan xatolar (v1.0 → v1.2)

1. `decision_engine.py` — `_extract_factors()` da `impact=0.0` bug tuzatildi
2. `gui.py` — Chat Anthropic API dan lokal engine ga o'tkazildi
3. `core/local_chat_engine.py` — yangi lokal NLU chat tizimi qo'shildi

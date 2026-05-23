"""
AI Judge System — Main Entry Point
Tizimni ishga tushirish
"""

import asyncio
import logging
import sys
import os

# Logging sozlash
logging.basicConfig(
    level   = logging.INFO,
    format  = "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt = "%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("main")

sys.path.insert(0, os.path.dirname(__file__))


async def run_api():
    """FastAPI serverni ishga tushirish"""
    import uvicorn
    from core.orchestrator import init_orchestrator
    from interface.api.main_api import app

    orc = await init_orchestrator()
    logger.info("Orchestrator tayyor, API serveri ishga tushmoqda...")

    config = uvicorn.Config(
        app         = app,
        host        = "0.0.0.0",
        port        = 8000,
        reload      = False,
        log_level   = "info",
        access_log  = True,
    )
    server = uvicorn.Server(config)
    await server.serve()


async def run_demo():
    """Demo — barcha asosiy komponentlarni sinab ko'rish"""
    from core.engine import CoreEngine
    from core.reasoning_engine import LogicType

    print("\n" + "="*60)
    print("   AI JUDGE SYSTEM v1.0.0 — DEMO REJIM")
    print("="*60 + "\n")

    engine = CoreEngine()
    ok     = await engine.initialize()
    print(f"[1] Tizim ishga tushdi: {'✓' if ok else '✗'}\n")

    # Ish yaratish
    resp = await engine.create_case(
        title       = "Kiberjinoyat ishi #2024-001",
        description = "Korporativ serverga ruxsatsiz kirish va ma'lumotlar o'g'irlash",
        case_type   = "cyber",
        parties     = [
            {"name": "Sardor Karimov", "role": "defendant"},
            {"name": "TechCorp LLC", "role": "victim"},
        ],
    )
    case_id = resp.data["id"]
    print(f"[2] Ish yaratildi: {resp.data['title']}")
    print(f"    ID: {case_id[:8]}...\n")

    # Dalillar qo'shish
    evidence_list = [
        {
            "type": "digital_evidence",
            "content": "10:42:17 da tashqaridan IP 185.220.101.x orqali SSH kirish",
            "reliability": 0.95, "relevance": 0.90, "supports_verdict": True,
            "source": "Server log",
        },
        {
            "type": "digital_evidence",
            "content": "600 MB ma'lumot tashqariga yuklangan (AWS S3 bucket)",
            "reliability": 0.92, "relevance": 0.88, "supports_verdict": True,
            "source": "Tarmoq tahlili",
        },
        {
            "type": "witness_testimony",
            "content": "IT xodim: o'sha kuni tizimda g'ayrioddiy harakatni ko'rdim",
            "reliability": 0.75, "relevance": 0.70, "supports_verdict": True,
            "source": "Guvoh",
        },
        {
            "type": "digital_evidence",
            "content": "Shubhali IP Sardorov uy Wi-Fi'ga tegishli (ISP tasdiqlagan)",
            "reliability": 0.88, "relevance": 0.92, "supports_verdict": True,
            "source": "ISP ma'lumotlari",
        },
    ]

    for ev in evidence_list:
        await engine.add_evidence(case_id, ev)
    print(f"[3] {len(evidence_list)} ta dalil qo'shildi\n")

    # Tahlil
    print("[4] Ish tahlil qilinmoqda...")
    result = await engine.analyze_case(case_id)

    if result.success:
        verdict = result.data["verdict"]
        plan    = result.data["plan_summary"]
        reason  = result.data["reasoning"]

        print(f"\n{'─'*50}")
        print("    TAHLIL NATIJALARI")
        print(f"{'─'*50}")
        print(f"  Hukm:      {verdict['verdict'].upper()}")
        print(f"  Ishonch:   {verdict['confidence']:.1%}")
        yakuniy = "Ha" if verdict['is_final'] else "Yoq (qoshimcha kerak)"
        print(f"  Yakuniy:   {yakuniy}")
        print(f"\n  Qonunlar:  {', '.join(verdict['applicable_laws']) or 'aniqlanmadi'}")
        print(f"\n  Bajarilgan vazifalar: {plan['tasks_total']}")
        print(f"  Tahlil vaqti: {result.duration_ms:.0f}ms")

        if verdict["recommendations"]:
            print(f"\n  Tavsiyalar:")
            for r in verdict["recommendations"]:
                print(f"    • {r}")
    else:
        print(f"  Xato: {result.error}")

    # Chat
    print(f"\n{'─'*50}")
    print("[5] Chat testi:")
    chat = await engine.chat(
        "Aybsizlik prezumpsiyasi nima va bu ishga qanday tegishli?",
        case_id=case_id,
    )
    if chat.success:
        print(f"  Savol: Aybsizlik prezumpsiyasi nima?")
        print(f"  Javob: {chat.data['answer'][:120]}...")
        print(f"  Ishonch: {chat.data['confidence']:.1%}")

    # Tizim holati
    health = await engine.health_check()
    print(f"\n{'─'*50}")
    print(f"[6] Tizim holati: {health['status'].upper()}")
    print(f"    Ishlash vaqti: {health['uptime_sec']}s")
    print(f"    Xotira: {health['memory']['short_term_count']} qisqa, "
          f"{health['memory']['long_term_count']} uzun")
    print(f"    Jami ishlar: {health['cases_total']}\n")

    print("="*60)
    print("   DEMO TUGADI — Barcha komponentlar ishlayapti!")
    print("="*60 + "\n")


async def run_tests():
    """Barcha testlarni ishga tushirish"""
    import subprocess
    tests = [
        "tests/test_ai_core.py",
        "tests/test_vision.py",
        "tests/test_audio.py",
        "tests/test_law.py",
    ]
    for test in tests:
        path = os.path.join(os.path.dirname(__file__), test)
        result = subprocess.run(
            [sys.executable, path],
            capture_output=True, text=True,
            cwd=os.path.dirname(__file__),
        )
        print(result.stdout)
        if result.returncode != 0:
            print(f"XATO: {result.stderr[:500]}")


def run_gui():
    """Tkinter grafik interfeysni ishga tushirish"""
    try:
        import os
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from gui import AIJudgeApp
        app = AIJudgeApp()
        app.mainloop()
    except ImportError as e:
        print(f"GUI yuklanmadi: {e}")
        print("Tkinter o'rnatilgan bo'lishi kerak (python3-tk).")
        sys.exit(1)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "gui"

    if mode == "gui":
        print("AI Judge System — Grafik interfeys ishga tushmoqda...")
        run_gui()
    elif mode == "api":
        print("API server ishga tushmoqda: http://0.0.0.0:8000")
        print("Docs: http://localhost:8000/docs")
        asyncio.run(run_api())
    elif mode == "test":
        asyncio.run(run_tests())
    elif mode == "demo":
        asyncio.run(run_demo())
    else:
        print(f"Noma'lum rejim: {mode}")
        print("Foydalanish: python main.py [gui|demo|api|test]")
        sys.exit(1)


if __name__ == "__main__":
    main()

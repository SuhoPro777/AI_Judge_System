"""
AI Judge System — Core Tests
"""
import asyncio
import sys
sys.path.insert(0, '/home/claude/AI_Judge_System')
import pytest

def run(coro):
    return asyncio.get_event_loop().run_until_complete(coro)

# ─── Config tests ────────────────────────────────────────────────────────────
def test_config_loads():
    from core.config import AppConfig
    cfg = AppConfig.load()
    assert cfg.core.system_name == "AI_Judge_System"
    assert cfg.core.api_port == 8000
    print("✓ Config test o'tdi")

# ─── Memory tests ────────────────────────────────────────────────────────────
def test_memory_store_retrieve():
    from core.memory_manager import MemoryManager, MemoryType
    mm = MemoryManager()
    async def _test():
        await mm.store("test_key", {"data": 42}, MemoryType.SHORT_TERM)
        val = await mm.retrieve("test_key")
        assert val == {"data": 42}
        sid = await mm.create_session(user_id="user1")
        assert sid is not None
        await mm.add_to_history(sid, "user", "Salom")
        session = await mm.get_session(sid)
        assert len(session.history) == 1
    run(_test())
    print("✓ Memory test o'tdi")

# ─── Reasoning tests ─────────────────────────────────────────────────────────
def test_reasoning_deductive():
    from core.reasoning_engine import ReasoningEngine, LogicType
    re = ReasoningEngine()
    async def _test():
        result = await re.reason(
            question="Ushbu shaxs aybdormi?",
            facts=[
                {"content": "Server logida izlar topildi", "source": "digital", "confidence": 0.92},
                {"content": "Guvoh ko'rgan", "source": "witness", "confidence": 0.80},
            ],
            logic_type=LogicType.DEDUCTIVE,
        )
        assert result.confidence > 0
        assert result.answer != ""
    run(_test())
    print("✓ Reasoning test o'tdi")

# ─── Planning tests ───────────────────────────────────────────────────────────
def test_planning_execute():
    from core.planning_engine import PlanningEngine, TaskPriority
    pe = PlanningEngine()
    async def echo_handler(message="", **kw):
        return f"done:{message}"
    pe.register("test", "echo", echo_handler)
    async def _test():
        plan = pe.create_plan("Test rejasi")
        t1 = pe.add_task(plan, "T1", "test", "echo", {"message": "hello"})
        t2 = pe.add_task(plan, "T2", "test", "echo", {"message": "world"}, dependencies=[t1.id])
        await pe.execute(plan)
        from core.planning_engine import TaskStatus, PlanStatus
        assert plan.status == PlanStatus.COMPLETED
        assert t1.result == "done:hello"
        assert t2.result == "done:world"
    run(_test())
    print("✓ Planning test o'tdi")

# ─── Decision tests ───────────────────────────────────────────────────────────
def test_decision_engine():
    from core.decision_engine import DecisionEngine
    de = DecisionEngine()
    async def _test():
        verdict = await de.decide(
            case_id="test_case",
            reasoning_result={"confidence": 0.82, "answer": "Aybdor"},
            legal_analysis={"compliance_score": 0.75, "applicable_articles": ["JK 168"],
                            "summary": "Qonun buzilgan"},
            evidence_analysis={"items": [
                {"id": "e1", "type": "digital_evidence", "summary": "Log fayl",
                 "relevance": 0.9, "reliability": 0.88, "supports_verdict": True},
                {"id": "e2", "type": "witness_testimony", "summary": "Guvoh",
                 "relevance": 0.7, "reliability": 0.75, "supports_verdict": True},
            ]},
        )
        assert verdict.case_id == "test_case"
        assert verdict.confidence >= 0
    run(_test())
    print("✓ Decision test o'tdi")

# ─── Engine tests ─────────────────────────────────────────────────────────────
def test_engine_full_flow():
    from core.engine import CoreEngine
    engine = CoreEngine()
    async def _test():
        ok = await engine.initialize()
        assert ok

        resp = await engine.create_case(
            title="To'liq test ishi",
            description="Kiberjinoyat sinov ishi",
            case_type="cyber",
            parties=[{"name": "Toshmat", "role": "defendant"}],
        )
        assert resp.success
        case_id = resp.data["id"]

        for i in range(3):
            await engine.add_evidence(case_id, {
                "type": "digital_evidence",
                "content": f"Dalil #{i+1}",
                "reliability": 0.8 + i*0.05,
                "relevance": 0.75,
                "supports_verdict": True,
            })

        resp2 = await engine.analyze_case(case_id)
        assert resp2.success
        assert "verdict" in resp2.data

        health = await engine.health_check()
        assert health["status"] == "ready"
        assert health["cases_total"] == 1
    run(_test())
    print("✓ Engine full flow test o'tdi")

# ─── Run all ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n=== AI Judge System — Core Tests ===\n")
    tests = [
        test_config_loads,
        test_memory_store_retrieve,
        test_reasoning_deductive,
        test_planning_execute,
        test_decision_engine,
        test_engine_full_flow,
    ]
    passed = 0
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"✗ {test.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} test muvaffaqiyatli")

"""
AI Judge System — Core Engine
Barcha modullarni boshqaruvchi asosiy mexanizm
"""

import asyncio
import logging
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional

from .config import AppConfig, config, SystemStatus
from .memory_manager import MemoryManager, MemoryType, MemoryPriority
from .reasoning_engine import ReasoningEngine, LogicType
from .planning_engine import PlanningEngine
from .decision_engine import DecisionEngine

logger = logging.getLogger(__name__)


# ─── Ish (Case) modeli ─────────────────────────────────────────────────────────

class CaseStatus(Enum):
    OPEN        = "open"
    ANALYZING   = "analyzing"
    CONCLUDED   = "concluded"
    APPEALED    = "appealed"
    CLOSED      = "closed"


@dataclass
class Case:
    """Huquqiy ish"""
    id: str                     = field(default_factory=lambda: str(uuid.uuid4()))
    title: str                  = ""
    description: str            = ""
    case_type: str              = "general"      # criminal | civil | cyber | ...
    status: CaseStatus          = CaseStatus.OPEN
    evidence: List[Dict]        = field(default_factory=list)
    parties: List[Dict]         = field(default_factory=list)    # Tomonlar
    laws: List[str]             = field(default_factory=list)    # Tegishli qonunlar
    created_at: float           = field(default_factory=time.time)
    updated_at: float           = field(default_factory=time.time)
    session_id: Optional[str]  = None
    metadata: Dict              = field(default_factory=dict)

    def add_evidence(self, evidence: dict):
        self.evidence.append({**evidence, "added_at": time.time()})
        self.updated_at = time.time()

    def to_dict(self) -> dict:
        return {
            "id":          self.id,
            "title":       self.title,
            "case_type":   self.case_type,
            "status":      self.status.value,
            "evidence_count": len(self.evidence),
            "parties":     self.parties,
            "created_at":  self.created_at,
        }


# ─── Engine natijasi ──────────────────────────────────────────────────────────

@dataclass
class EngineResponse:
    """Engine javob formati"""
    request_id: str             = field(default_factory=lambda: str(uuid.uuid4()))
    success: bool               = True
    data: Any                   = None
    error: Optional[str]        = None
    duration_ms: float          = 0.0
    session_id: Optional[str]  = None
    metadata: Dict              = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "request_id":  self.request_id,
            "success":     self.success,
            "data":        self.data,
            "error":       self.error,
            "duration_ms": round(self.duration_ms, 2),
            "session_id":  self.session_id,
        }


# ─── Core Engine ──────────────────────────────────────────────────────────────

class CoreEngine:
    """
    AI Judge System asosiy mexanizmi.

    Barcha modullarni uyg'unlashtiradi:
    - MemoryManager    → xotira
    - ReasoningEngine  → mantiqiy fikrlash
    - PlanningEngine   → vazifalarni rejalashtirish
    - DecisionEngine   → qaror qabul qilish

    Ishlatish:
        engine = CoreEngine()
        await engine.initialize()
        result = await engine.analyze_case(case)
    """

    def __init__(self, app_config: AppConfig = None):
        self.config          = app_config or config
        self.status          = SystemStatus.INITIALIZING
        self._start_time     = time.time()

        # Asosiy komponentlar
        self.memory    = MemoryManager(
            max_short_term = 2000,
            max_working    = 1000,
        )
        self.reasoning = ReasoningEngine()
        self.planning  = PlanningEngine(max_parallel=self.config.core.max_workers)
        self.decision  = DecisionEngine()

        # Ish ro'yxati
        self._cases: Dict[str, Case] = {}

        # Handler ro'yxatdan o'tkazish
        self._register_handlers()

        logger.info(f"{self.config.core.system_name} v{self.config.core.version} ishga tushdi")

    # ─── Ishga tushirish ─────────────────────────────────────────────────────

    async def initialize(self) -> bool:
        """Tizimni to'liq ishga tushirish"""
        try:
            logger.info("Tizim ishga tushirilmoqda...")

            # Xotira tekshiruvi
            test_key = "init_test"
            await self.memory.store(test_key, "ok", MemoryType.SHORT_TERM)
            val = await self.memory.retrieve(test_key)
            assert val == "ok", "Xotira testi muvaffaqiyatsiz"

            self.status = SystemStatus.READY
            logger.info("✓ Tizim tayyor")
            return True

        except Exception as e:
            self.status = SystemStatus.ERROR
            logger.error(f"Ishga tushirish xatosi: {e}")
            return False

    async def shutdown(self):
        """Tizimni to'xtatish"""
        logger.info("Tizim to'xtatilmoqda...")
        self.status = SystemStatus.SHUTDOWN
        await self.memory.clear_expired()
        logger.info("✓ Tizim to'xtatildi")

    # ─── Ish boshqaruvi ───────────────────────────────────────────────────────

    async def create_case(
        self,
        title: str,
        description: str,
        case_type: str      = "general",
        parties: list       = None,
        user_id: str        = None,
    ) -> EngineResponse:
        """Yangi ish yaratish"""
        start = time.time()
        try:
            session_id = await self.memory.create_session(user_id=user_id)

            case = Case(
                title       = title,
                description = description,
                case_type   = case_type,
                parties     = parties or [],
                session_id  = session_id,
            )
            self._cases[case.id] = case

            # Xotiraga saqlash
            await self.memory.store(
                key        = f"case:{case.id}",
                value      = case.to_dict(),
                memory_type= MemoryType.LONG_TERM,
                priority   = MemoryPriority.HIGH,
                tags       = ["case", case_type],
                session_id = session_id,
            )

            logger.info(f"Yangi ish yaratildi: {case.id} — {title}")
            return EngineResponse(
                success    = True,
                data       = case.to_dict(),
                session_id = session_id,
                duration_ms= (time.time() - start) * 1000,
            )

        except Exception as e:
            logger.error(f"Ish yaratish xatosi: {e}")
            return EngineResponse(success=False, error=str(e))

    async def add_evidence(
        self,
        case_id: str,
        evidence: dict,
    ) -> EngineResponse:
        """Ishga dalil qo'shish"""
        start = time.time()
        case  = self._cases.get(case_id)
        if not case:
            return EngineResponse(success=False, error=f"Ish topilmadi: {case_id}")

        case.add_evidence(evidence)
        return EngineResponse(
            success    = True,
            data       = {"case_id": case_id, "evidence_count": len(case.evidence)},
            duration_ms= (time.time() - start) * 1000,
        )

    # ─── Tahlil ───────────────────────────────────────────────────────────────

    async def analyze_case(
        self,
        case_id: str,
        reasoning_mode: str = "standard",
    ) -> EngineResponse:
        """
        Ishni to'liq tahlil qilish.
        ReasoningEngine + DecisionEngine birgalikda ishlaydi.
        """
        start = time.time()

        case = self._cases.get(case_id)
        if not case:
            return EngineResponse(success=False, error=f"Ish topilmadi: {case_id}")

        if self.status != SystemStatus.READY:
            return EngineResponse(success=False, error="Tizim tayyor emas")

        try:
            case.status = CaseStatus.ANALYZING
            self.status = SystemStatus.PROCESSING

            # 1. Rejani yaratish va bajarish
            plan = self.planning.case_analysis_plan({
                "id":          case_id,
                "title":       case.title,
                "case_type":   case.case_type,
                "evidence":    case.evidence,
            })

            await self.planning.execute(
                plan,
                on_task_complete = self._on_task_complete,
                on_task_error    = self._on_task_error,
            )

            # 2. Mantiqiy tahlil
            logic_type = LogicType.DEDUCTIVE if case.laws else LogicType.ABDUCTIVE
            reasoning  = await self.reasoning.reason(
                question = f"'{case.title}' ishida qonun buzilganmi?",
                facts    = case.evidence,
                logic_type = logic_type,
            )

            # 3. Mock huquqiy tahlil (keyinchalik law/ moduli bilan bog'lanadi)
            legal_analysis = self._mock_legal_analysis(case)

            # 4. Mock dalillar tahlili
            evidence_analysis = self._mock_evidence_analysis(case)

            # 5. Yakuniy qaror
            verdict = await self.decision.decide(
                case_id          = case_id,
                reasoning_result = reasoning.to_dict(),
                legal_analysis   = legal_analysis,
                evidence_analysis= evidence_analysis,
                context          = case.metadata,
            )

            case.status    = CaseStatus.CONCLUDED
            self.status    = SystemStatus.READY

            # Xotiraga saqlash
            await self.memory.remember(
                key   = f"verdict:{case_id}",
                value = verdict.to_dict(),
                tags  = ["verdict", case.case_type],
            )

            duration = (time.time() - start) * 1000
            logger.info(f"Tahlil tugadi: {case_id} — {duration:.0f}ms")

            return EngineResponse(
                success    = True,
                data       = {
                    "case":        case.to_dict(),
                    "verdict":     verdict.to_dict(),
                    "reasoning":   reasoning.to_dict(),
                    "plan_summary": plan.summary(),
                },
                session_id  = case.session_id,
                duration_ms = duration,
            )

        except Exception as e:
            case.status = CaseStatus.OPEN
            self.status = SystemStatus.READY
            logger.error(f"Tahlil xatosi [{case_id}]: {e}")
            return EngineResponse(success=False, error=str(e))

    # ─── Chat interfeysi ──────────────────────────────────────────────────────

    async def chat(
        self,
        message: str,
        session_id: str = None,
        case_id: str    = None,
    ) -> EngineResponse:
        """
        Foydalanuvchi bilan suhbat.
        Huquqiy savollar va ish tahlillariga javob beradi.
        """
        start = time.time()

        # Sessiya
        if not session_id:
            session_id = await self.memory.create_session()

        await self.memory.add_to_history(session_id, "user", message)

        # Kontekst: ish ma'lumotlari
        context = {}
        if case_id and case_id in self._cases:
            context["case"] = self._cases[case_id].to_dict()

        # Fikrlash
        reasoning = await self.reasoning.reason(
            question  = message,
            facts     = [{"content": message, "source": "user", "confidence": 1.0}],
            logic_type= LogicType.ABDUCTIVE,
        )

        answer = reasoning.answer
        await self.memory.add_to_history(session_id, "assistant", answer)

        return EngineResponse(
            success    = True,
            data       = {
                "answer":     answer,
                "confidence": reasoning.confidence,
                "warnings":   reasoning.warnings,
            },
            session_id  = session_id,
            duration_ms = (time.time() - start) * 1000,
        )

    # ─── Tizim holati ─────────────────────────────────────────────────────────

    async def health_check(self) -> dict:
        return {
            "status":      self.status.value,
            "version":     self.config.core.version,
            "uptime_sec":  round(time.time() - self._start_time, 1),
            "memory":      self.memory.get_stats(),
            "cases_total": len(self._cases),
            "cases_open":  sum(1 for c in self._cases.values() if c.status == CaseStatus.OPEN),
        }

    # ─── Ichki metodlar ───────────────────────────────────────────────────────

    def _register_handlers(self):
        """Planning engine uchun handlerlarni ro'yxatdan o'tkazish"""
        self.planning.register_module("core", {
            "conclude": self._handler_conclude,
        })
        self.planning.register_module("evidence", {
            "collect": self._handler_collect_evidence,
        })
        self.planning.register_module("law", {
            "analyze": self._handler_law_analyze,
        })
        self.planning.register_module("vision", {
            "analyze_media": self._handler_media,
        })

    async def _handler_conclude(self, case_id: str, _context: dict = None, **kw):
        logger.debug(f"Xulosa: {case_id}")
        return {"concluded": True}

    async def _handler_collect_evidence(self, case_id: str, _context: dict = None, **kw):
        case = self._cases.get(case_id)
        return {"collected": len(case.evidence) if case else 0}

    async def _handler_law_analyze(self, case_id: str, _context: dict = None, **kw):
        case = self._cases.get(case_id)
        return self._mock_legal_analysis(case) if case else {}

    async def _handler_media(self, case_id: str, _context: dict = None, **kw):
        return {"media_analyzed": True}

    def _mock_legal_analysis(self, case: Case) -> dict:
        """Mock huquqiy tahlil — keyinchalik law/ moduli bilan almashtiriladi"""
        return {
            "summary":             f"{case.case_type} ish uchun huquqiy tahlil",
            "compliance_score":    0.70,
            "applicable_articles": case.laws or ["Umumiy qonun 1-modda"],
            "violations":          [],
            "recommendations":     ["Huquqiy maslahat olinsin"],
        }

    def _mock_evidence_analysis(self, case: Case) -> dict:
        """Mock dalillar tahlili — keyinchalik evidence/ moduli bilan almashtiriladi"""
        items = []
        for i, ev in enumerate(case.evidence):
            items.append({
                "id":              ev.get("id", str(uuid.uuid4())),
                "type":            ev.get("type", "physical_evidence"),
                "summary":         ev.get("content", "")[:100],
                "relevance":       ev.get("relevance", 0.7),
                "reliability":     ev.get("reliability", 0.75),
                "supports_verdict": ev.get("supports_verdict"),
            })
        return {"items": items, "total": len(items)}

    async def _on_task_complete(self, plan, task):
        logger.debug(f"  ✓ {task.name} — {task.duration_ms:.0f}ms")

    async def _on_task_error(self, plan, task, error=None):
        logger.warning(f"  ✗ {task.name} — {task.error}")

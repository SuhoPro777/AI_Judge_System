"""
AI Judge System — Reasoning Engine
Mantiqiy fikrlash: dalillarni tahlil qilish, xulosa chiqarish
"""

import asyncio
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


# ─── Turlari ──────────────────────────────────────────────────────────────────

class ReasoningStep(Enum):
    OBSERVE       = "observe"       # Dalillarni kuzatish
    ANALYZE       = "analyze"       # Tahlil qilish
    HYPOTHESIZE   = "hypothesize"   # Gipoteza tuzish
    TEST          = "test"          # Gipotezani tekshirish
    INFER         = "infer"         # Xulosa chiqarish
    VERIFY        = "verify"        # Tasdiqlash
    CONCLUDE      = "conclude"      # Yakuniy xulosa


class LogicType(Enum):
    DEDUCTIVE   = "deductive"    # Umumdan xususiyga
    INDUCTIVE   = "inductive"    # Xususiydan umumiyga
    ABDUCTIVE   = "abductive"    # Eng yaxshi tushuntirish
    ANALOGICAL  = "analogical"   # O'xshashlik orqali
    CAUSAL      = "causal"       # Sabab-natija


class ConfidenceLevel(Enum):
    VERY_LOW    = 0.1
    LOW         = 0.3
    MEDIUM      = 0.5
    HIGH        = 0.7
    VERY_HIGH   = 0.9
    CERTAIN     = 1.0


# ─── Ma'lumot modellari ───────────────────────────────────────────────────────

@dataclass
class Fact:
    """Bitta fakt yoki dalil"""
    id: str
    content: str
    source: str
    confidence: float          = 0.8
    verified: bool             = False
    timestamp: float           = field(default_factory=time.time)
    tags: List[str]            = field(default_factory=list)
    metadata: Dict             = field(default_factory=dict)

    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())


@dataclass
class Hypothesis:
    """Gipoteza — tekshirilayotgan taxmin"""
    id: str
    statement: str
    supporting_facts: List[str]    = field(default_factory=list)  # Fact ID lar
    contradicting_facts: List[str] = field(default_factory=list)
    confidence: float              = 0.5
    logic_type: LogicType          = LogicType.ABDUCTIVE
    tested: bool                   = False
    verified: bool                 = False

    @property
    def support_ratio(self) -> float:
        total = len(self.supporting_facts) + len(self.contradicting_facts)
        if total == 0:
            return 0.5
        return len(self.supporting_facts) / total


@dataclass
class ReasoningChain:
    """Fikrlash zanjiri — bir masala bo'yicha to'liq mantiq"""
    id: str                        = field(default_factory=lambda: str(uuid.uuid4()))
    question: str                  = ""
    facts: List[Fact]              = field(default_factory=list)
    hypotheses: List[Hypothesis]   = field(default_factory=list)
    steps: List[Dict]              = field(default_factory=list)   # Har bir qadam
    conclusion: Optional[str]      = None
    confidence: float              = 0.0
    logic_type: LogicType          = LogicType.DEDUCTIVE
    created_at: float              = field(default_factory=time.time)
    completed_at: Optional[float]  = None
    duration_ms: Optional[float]   = None

    def add_step(self, step: ReasoningStep, description: str, data: dict = None):
        self.steps.append({
            "step":        step.value,
            "description": description,
            "timestamp":   time.time(),
            "data":        data or {},
        })

    def complete(self, conclusion: str, confidence: float):
        self.conclusion    = conclusion
        self.confidence    = confidence
        self.completed_at  = time.time()
        self.duration_ms   = (self.completed_at - self.created_at) * 1000


@dataclass
class ReasoningResult:
    """Fikrlash natijasi"""
    chain: ReasoningChain
    answer: str
    confidence: float
    confidence_level: ConfidenceLevel
    key_facts: List[Fact]
    best_hypothesis: Optional[Hypothesis]
    alternative_conclusions: List[str] = field(default_factory=list)
    warnings: List[str]                = field(default_factory=list)
    recommendations: List[str]         = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "answer":        self.answer,
            "confidence":    self.confidence,
            "confidence_level": self.confidence_level.name,
            "key_facts_count": len(self.key_facts),
            "duration_ms":   self.chain.duration_ms,
            "warnings":      self.warnings,
            "recommendations": self.recommendations,
            "alternative_conclusions": self.alternative_conclusions,
        }


# ─── Reasoning Engine ─────────────────────────────────────────────────────────

class ReasoningEngine:
    """
    AI tizimining mantiqiy fikrlash mexanizmi.

    Qo'llab-quvvatlanadigan mantiq turlari:
    - Deduktiv: Qonundan aniq holatga
    - Induktiv: Ko'p dalildan umumiy xulosa
    - Abduktiv: Eng yaxshi tushuntirish
    - Kauzal: Sabab-natija tahlili
    """

    def __init__(self, llm_client=None):
        self._llm        = llm_client
        self._fact_store: Dict[str, Fact]       = {}
        self._hypo_store: Dict[str, Hypothesis] = {}
        self._chains:     Dict[str, ReasoningChain] = {}
        self._lock        = asyncio.Lock()

    # ─── Asosiy fikrlash ─────────────────────────────────────────────────────

    async def reason(
        self,
        question: str,
        facts: List[Dict],
        logic_type: LogicType = LogicType.ABDUCTIVE,
        depth: int            = 3,
    ) -> ReasoningResult:
        """
        Asosiy fikrlash metodi.

        :param question:   Savol yoki hal qilish kerak bo'lgan masala
        :param facts:      Berilgan dalillar ro'yxati
        :param logic_type: Mantiq turi
        :param depth:      Fikrlash chuqurligi (1-5)
        :return:           ReasoningResult
        """
        chain = ReasoningChain(question=question, logic_type=logic_type)

        # 1. KUZATISH — dalillarni ro'yxatga olish
        chain.add_step(ReasoningStep.OBSERVE, f"{len(facts)} ta dalil qabul qilindi")
        parsed_facts = self._parse_facts(facts)
        chain.facts  = parsed_facts

        # 2. TAHLIL — dalillarni guruhlash va baholash
        chain.add_step(ReasoningStep.ANALYZE, "Dalillar tahlil qilinmoqda")
        analyzed = await self._analyze_facts(parsed_facts)

        # 3. GIPOTEZA — mumkin bo'lgan xulosalar
        chain.add_step(ReasoningStep.HYPOTHESIZE, "Gipotezalar tuzilmoqda")
        hypotheses = await self._generate_hypotheses(question, parsed_facts, logic_type)
        chain.hypotheses = hypotheses

        # 4. TEKSHIRISH — har bir gipotezani dalillar bilan solishtirish
        chain.add_step(ReasoningStep.TEST, "Gipotezalar tekshirilmoqda")
        tested = await self._test_hypotheses(hypotheses, parsed_facts)

        # 5. XULOSA CHIQARISH
        chain.add_step(ReasoningStep.INFER, "Xulosa chiqarilmoqda")
        best_hypo, confidence, warnings = self._select_best_hypothesis(tested)

        # 6. TASDIQLASH
        chain.add_step(ReasoningStep.VERIFY, "Xulosa tasdiqlanmoqda")
        verified = await self._verify_conclusion(best_hypo, parsed_facts)

        # 7. YAKUNIY XULOSA
        conclusion    = best_hypo.statement if best_hypo else "Yetarli dalil yo'q"
        final_conf    = confidence * (1.1 if verified else 0.9)
        final_conf    = min(final_conf, 1.0)

        chain.add_step(ReasoningStep.CONCLUDE, conclusion)
        chain.complete(conclusion, final_conf)

        # Key facts — eng muhim dalillar
        key_facts = self._extract_key_facts(parsed_facts, best_hypo)

        # Alternativ xulosalar
        alternatives = [
            h.statement for h in tested
            if h != best_hypo and h.confidence > 0.3
        ][:3]

        # Tavsiyalar
        recommendations = self._generate_recommendations(
            confidence=final_conf,
            warnings=warnings,
            facts_count=len(parsed_facts),
        )

        conf_level = self._to_confidence_level(final_conf)

        result = ReasoningResult(
            chain                   = chain,
            answer                  = conclusion,
            confidence              = final_conf,
            confidence_level        = conf_level,
            key_facts               = key_facts,
            best_hypothesis         = best_hypo,
            alternative_conclusions = alternatives,
            warnings                = warnings,
            recommendations         = recommendations,
        )

        async with self._lock:
            self._chains[chain.id] = chain

        return result

    # ─── Mantiq turi bo'yicha maxsus metodlar ─────────────────────────────────

    async def deductive_reason(
        self,
        premises: List[str],
        question: str,
    ) -> ReasoningResult:
        """Deduktiv mantiq: Umumiy qoida + aniq hol → xulosa"""
        facts = [{"content": p, "source": "premise", "confidence": 0.95} for p in premises]
        return await self.reason(question, facts, LogicType.DEDUCTIVE)

    async def inductive_reason(
        self,
        observations: List[Dict],
        question: str,
    ) -> ReasoningResult:
        """Induktiv mantiq: Ko'p kuzatuv → umumiy xulosa"""
        return await self.reason(question, observations, LogicType.INDUCTIVE)

    async def causal_reason(
        self,
        cause: str,
        effects: List[str],
        question: str,
    ) -> ReasoningResult:
        """Kauzal mantiq: Sabab va natijalar tahlili"""
        facts = [{"content": cause, "source": "cause", "confidence": 0.9}]
        for e in effects:
            facts.append({"content": e, "source": "effect", "confidence": 0.8})
        return await self.reason(question, facts, LogicType.CAUSAL)

    # ─── Fakt boshqaruvi ─────────────────────────────────────────────────────

    def add_fact(self, content: str, source: str, confidence: float = 0.8) -> Fact:
        fact = Fact(
            id         = str(uuid.uuid4()),
            content    = content,
            source     = source,
            confidence = confidence,
        )
        self._fact_store[fact.id] = fact
        return fact

    def get_chain(self, chain_id: str) -> Optional[ReasoningChain]:
        return self._chains.get(chain_id)

    # ─── Yordamchi (ichki) metodlar ──────────────────────────────────────────

    def _parse_facts(self, raw_facts: List[Dict]) -> List[Fact]:
        result = []
        for i, f in enumerate(raw_facts):
            if isinstance(f, Fact):
                result.append(f)
            elif isinstance(f, dict):
                fact = Fact(
                    id         = f.get("id", str(uuid.uuid4())),
                    content    = f.get("content", ""),
                    source     = f.get("source", f"source_{i}"),
                    confidence = f.get("confidence", 0.7),
                    verified   = f.get("verified", False),
                    tags       = f.get("tags", []),
                )
                result.append(fact)
        return result

    async def _analyze_facts(self, facts: List[Fact]) -> Dict:
        """Dalillarni guruhlash va og'irliklarini hisoblash"""
        verified      = [f for f in facts if f.verified]
        unverified    = [f for f in facts if not f.verified]
        avg_conf      = sum(f.confidence for f in facts) / len(facts) if facts else 0

        return {
            "total":         len(facts),
            "verified":      len(verified),
            "unverified":    len(unverified),
            "avg_confidence": avg_conf,
            "strong_facts":  [f for f in facts if f.confidence >= 0.8],
            "weak_facts":    [f for f in facts if f.confidence < 0.5],
        }

    async def _generate_hypotheses(
        self,
        question: str,
        facts: List[Fact],
        logic_type: LogicType,
    ) -> List[Hypothesis]:
        """
        Faktlar asosida gipotezalar yaratish.
        Real tizimda LLM ishlatiladi.
        """
        # LLM mavjud bo'lsa, u orqali gipoteza yaratish
        if self._llm:
            return await self._llm_generate_hypotheses(question, facts, logic_type)

        # Oddiy heuristik (demo uchun)
        hypotheses = []

        # Asosiy gipoteza: yuqori ishonchli faktlar asosida
        strong = [f for f in facts if f.confidence >= 0.8]
        if strong:
            h = Hypothesis(
                id        = str(uuid.uuid4()),
                statement = f"Yuqori ishonchli {len(strong)} ta dalil asosida: {question}",
                supporting_facts = [f.id for f in strong],
                confidence= sum(f.confidence for f in strong) / len(strong),
                logic_type= logic_type,
            )
            hypotheses.append(h)

        # Alternativ gipoteza: past ishonchli faktlar
        weak = [f for f in facts if f.confidence < 0.5]
        if weak:
            h = Hypothesis(
                id        = str(uuid.uuid4()),
                statement = f"Shubhali dalillar mavjud, qo'shimcha tekshiruv kerak",
                contradicting_facts = [f.id for f in weak],
                confidence= 0.4,
                logic_type= logic_type,
            )
            hypotheses.append(h)

        return hypotheses

    async def _test_hypotheses(
        self,
        hypotheses: List[Hypothesis],
        facts: List[Fact],
    ) -> List[Hypothesis]:
        """Har bir gipotezani dalillar bilan solishtirish"""
        fact_map = {f.id: f for f in facts}

        for hypo in hypotheses:
            supporting_conf = [
                fact_map[fid].confidence
                for fid in hypo.supporting_facts
                if fid in fact_map
            ]
            contradicting_conf = [
                fact_map[fid].confidence
                for fid in hypo.contradicting_facts
                if fid in fact_map
            ]

            # Ishonch darajasini hisoblash
            if supporting_conf:
                support_score = sum(supporting_conf) / len(supporting_conf)
            else:
                support_score = 0.3

            if contradicting_conf:
                contra_score = sum(contradicting_conf) / len(contradicting_conf)
                hypo.confidence = support_score * (1 - contra_score * 0.5)
            else:
                hypo.confidence = support_score

            hypo.tested = True

        return sorted(hypotheses, key=lambda h: h.confidence, reverse=True)

    async def _verify_conclusion(
        self,
        hypothesis: Optional[Hypothesis],
        facts: List[Fact],
    ) -> bool:
        if not hypothesis:
            return False
        verified_facts = [f for f in facts if f.verified]
        return len(verified_facts) >= 1 and hypothesis.confidence >= 0.6

    def _select_best_hypothesis(
        self,
        hypotheses: List[Hypothesis],
    ) -> Tuple[Optional[Hypothesis], float, List[str]]:
        warnings = []
        if not hypotheses:
            return None, 0.0, ["Gipoteza yaratilmadi"]

        best = hypotheses[0]

        # Ogohlantirishlar
        if best.confidence < 0.5:
            warnings.append("Ishonch darajasi past — qo'shimcha dalil kerak")
        if len(hypotheses) > 1 and abs(hypotheses[0].confidence - hypotheses[1].confidence) < 0.1:
            warnings.append("Ikkita o'xshash gipoteza mavjud — ko'proq tahlil kerak")

        return best, best.confidence, warnings

    def _extract_key_facts(
        self,
        facts: List[Fact],
        hypothesis: Optional[Hypothesis],
    ) -> List[Fact]:
        if not hypothesis:
            return sorted(facts, key=lambda f: f.confidence, reverse=True)[:5]

        key_ids = set(hypothesis.supporting_facts[:5])
        key     = [f for f in facts if f.id in key_ids]
        rest    = sorted(
            [f for f in facts if f.id not in key_ids],
            key=lambda f: f.confidence, reverse=True
        )
        return (key + rest)[:5]

    def _generate_recommendations(
        self,
        confidence: float,
        warnings: List[str],
        facts_count: int,
    ) -> List[str]:
        recs = []
        if confidence < 0.5:
            recs.append("Ko'proq dalil to'plash tavsiya etiladi")
        if facts_count < 3:
            recs.append("Kamida 3 ta mustaqil dalil taqdim etilishi kerak")
        if warnings:
            recs.append("Yuqoridagi ogohlantirishlarga e'tibor bering")
        if confidence >= 0.8:
            recs.append("Xulosa yuqori ishonch bilan tasdiqlangan")
        return recs

    def _to_confidence_level(self, conf: float) -> ConfidenceLevel:
        if conf >= 0.95: return ConfidenceLevel.CERTAIN
        if conf >= 0.85: return ConfidenceLevel.VERY_HIGH
        if conf >= 0.65: return ConfidenceLevel.HIGH
        if conf >= 0.45: return ConfidenceLevel.MEDIUM
        if conf >= 0.25: return ConfidenceLevel.LOW
        return ConfidenceLevel.VERY_LOW

    async def _llm_generate_hypotheses(
        self,
        question: str,
        facts: List[Fact],
        logic_type: LogicType,
    ) -> List[Hypothesis]:
        """LLM orqali gipoteza yaratish (kelajakda amalga oshiriladi)"""
        raise NotImplementedError("LLM integratsiyasi keyingi bosqichda")

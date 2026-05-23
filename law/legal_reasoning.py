"""
AI Judge System — Legal Reasoning
Huquqiy mantiq va qonun talqini
"""

import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


class LegalPrinciple(Enum):
    PRESUMPTION_OF_INNOCENCE = "presumption_of_innocence"
    DUE_PROCESS              = "due_process"
    BURDEN_OF_PROOF          = "burden_of_proof"
    DOUBLE_JEOPARDY          = "double_jeopardy"
    RIGHT_TO_COUNSEL         = "right_to_counsel"
    PROPORTIONALITY          = "proportionality"


class LegalOutcome(Enum):
    VIOLATION     = "violation"
    NO_VIOLATION  = "no_violation"
    UNCERTAIN     = "uncertain"
    NEEDS_REVIEW  = "needs_review"


@dataclass
class LegalArticle:
    code:        str             # "JK", "FK", "Ma'muriy kodeks"
    article_num: str             # "168", "112-1"
    title:       str
    text:        str
    penalties:   List[str]       = field(default_factory=list)
    elements:    List[str]       = field(default_factory=list)   # Jinoyat tarkibi
    min_penalty: Optional[str]  = None
    max_penalty: Optional[str]  = None


@dataclass
class LegalAnalysisResult:
    case_id:          str
    applicable_laws:  List[LegalArticle]
    violated_laws:    List[LegalArticle]
    outcome:          LegalOutcome
    confidence:       float
    reasoning:        str
    principles_applied: List[str]
    recommended_action: str
    created_at:       float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {
            "case_id":         self.case_id,
            "applicable_laws": [f"{a.code} {a.article_num}" for a in self.applicable_laws],
            "violated_laws":   [f"{a.code} {a.article_num}" for a in self.violated_laws],
            "outcome":         self.outcome.value,
            "confidence":      self.confidence,
            "reasoning":       self.reasoning,
            "recommended_action": self.recommended_action,
        }


class LegalReasoning:
    """
    Huquqiy mantiq mexanizmi.
    Voqeani qonun bilan solishtiradi va xulosalar chiqaradi.
    """

    def __init__(self, law_database=None):
        self._law_db = law_database
        self._precedents: List[dict] = []

    async def analyze(
        self,
        case_description: str,
        case_type:        str,
        evidence_summary: List[str],
        case_id:          str = None,
    ) -> LegalAnalysisResult:
        """Ishni huquqiy tahlil qilish"""

        # 1. Tegishli qonunlarni topish
        applicable = await self._find_applicable_laws(case_description, case_type)

        # 2. Qonun buzilishini aniqlash
        violated, confidence = self._check_violations(applicable, evidence_summary)

        # 3. Huquqiy prinsiplarni qo'llash
        principles = self._apply_principles(case_description, evidence_summary)

        # 4. Natijani aniqlash
        outcome = self._determine_outcome(violated, confidence, evidence_summary)

        # 5. Asoslash
        reasoning = self._build_reasoning(applicable, violated, principles, outcome)

        return LegalAnalysisResult(
            case_id            = case_id or str(uuid.uuid4()),
            applicable_laws    = applicable,
            violated_laws      = violated,
            outcome            = outcome,
            confidence         = confidence,
            reasoning          = reasoning,
            principles_applied = [p.value for p in principles],
            recommended_action = self._recommend_action(outcome, violated),
        )

    async def _find_applicable_laws(
        self,
        description: str,
        case_type:   str,
    ) -> List[LegalArticle]:
        """Ishga tegishli qonunlarni topish"""
        # Real tizimda: law_database dan semantic search
        # Demo: case_type ga asoslanib
        laws_map = {
            "criminal": [
                LegalArticle("JK", "168", "Firibgarlik", "Firibgarlik — boshqa shaxsni aldash...",
                             ["jarima", "ozodlikdan mahrum etish"], min_penalty="200 BHM", max_penalty="5 yil"),
                LegalArticle("JK", "164", "O'g'irlik", "O'g'irlik — birovning mol-mulkini...",
                             ["jarima", "ozodlikdan mahrum etish"], max_penalty="3 yil"),
            ],
            "cyber": [
                LegalArticle("JK", "278", "Kompyuter jinoyatlari", "Ruxsatsiz kirish...",
                             ["jarima", "ozodlikdan mahrum etish"], max_penalty="5 yil"),
            ],
            "civil": [
                LegalArticle("FK", "14", "Mulk huquqi", "Fuqarolar mulk huquqiga ega...", []),
                LegalArticle("FK", "327", "Shartnoma majburiyatlari", "Shartnoma bajarilishi...", []),
            ],
        }
        return laws_map.get(case_type, laws_map["criminal"])

    def _check_violations(
        self,
        laws:     List[LegalArticle],
        evidence: List[str],
    ) -> Tuple[List[LegalArticle], float]:
        """Qonun buzilishini tekshirish"""
        violated   = []
        confidence = 0.5

        if not evidence:
            return [], 0.3

        ev_text = " ".join(evidence).lower()
        for law in laws:
            keywords = law.elements or [law.title.lower()]
            hit = sum(1 for kw in keywords if kw.lower() in ev_text)
            if hit > 0 or len(evidence) >= 2:
                violated.append(law)
                confidence = min(confidence + 0.15 * hit + 0.1 * len(evidence), 0.95)

        return violated, round(confidence, 3)

    def _apply_principles(
        self,
        case_description: str,
        evidence:         List[str],
    ) -> List[LegalPrinciple]:
        """Tegishli huquqiy prinsiplarni aniqlash"""
        principles = [LegalPrinciple.PRESUMPTION_OF_INNOCENCE, LegalPrinciple.DUE_PROCESS]
        if evidence:
            principles.append(LegalPrinciple.BURDEN_OF_PROOF)
        return principles

    def _determine_outcome(
        self,
        violated:   List[LegalArticle],
        confidence: float,
        evidence:   List[str],
    ) -> LegalOutcome:
        if not violated or not evidence:
            return LegalOutcome.NO_VIOLATION
        if confidence >= 0.75:
            return LegalOutcome.VIOLATION
        if confidence >= 0.50:
            return LegalOutcome.UNCERTAIN
        return LegalOutcome.NEEDS_REVIEW

    def _build_reasoning(
        self,
        applicable: List[LegalArticle],
        violated:   List[LegalArticle],
        principles: List[LegalPrinciple],
        outcome:    LegalOutcome,
    ) -> str:
        lines = ["=== HUQUQIY ASOSLAR ==="]
        lines.append(f"\nQo'llaniladigan qonunlar ({len(applicable)} ta):")
        for law in applicable:
            lines.append(f"  • {law.code} {law.article_num} — {law.title}")

        if violated:
            lines.append(f"\nBuzilgan qonunlar ({len(violated)} ta):")
            for law in violated:
                lines.append(f"  ⚠ {law.code} {law.article_num} — {law.title}")
                if law.max_penalty:
                    lines.append(f"    Maksimal jazo: {law.max_penalty}")

        lines.append(f"\nHuquqiy prinsiplar: {', '.join(p.value for p in principles)}")
        lines.append(f"\nXulosa: {outcome.value.upper()}")
        return "\n".join(lines)

    def _recommend_action(
        self,
        outcome:  LegalOutcome,
        violated: List[LegalArticle],
    ) -> str:
        if outcome == LegalOutcome.VIOLATION:
            penalties = [p for law in violated for p in law.penalties]
            return f"Javobgarlikka tortish tavsiya etiladi: {', '.join(set(penalties)) or 'jazo qo\'llanilsin'}"
        if outcome == LegalOutcome.UNCERTAIN:
            return "Qo'shimcha tergov o'tkazish va dalillarni to'ldirish kerak"
        if outcome == LegalOutcome.NEEDS_REVIEW:
            return "Yuqori instansiyaga yuborish tavsiya etiladi"
        return "Ish bekor qilinishi mumkin — qonun buzilishi aniqlanmadi"

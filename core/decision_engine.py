"""
AI Judge System — Decision Engine
Yakuniy qaror qabul qilish: barcha ma'lumotlarni birlashtirish
"""

import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


# ─── Turlari ──────────────────────────────────────────────────────────────────

class VerdictType(Enum):
    GUILTY        = "guilty"          # Aybdor
    NOT_GUILTY    = "not_guilty"      # Aybsiz
    INSUFFICIENT  = "insufficient"    # Dalil yetarli emas
    SUSPENDED     = "suspended"       # To'xtatilgan
    DISMISSED     = "dismissed"       # Bekor qilingan
    REFERRED      = "referred"        # Boshqa organga yo'naltirilgan


class DecisionWeight(Enum):
    """Omillarning og'irligi"""
    PHYSICAL_EVIDENCE = 0.30    # Moddiy dalil
    WITNESS_TESTIMONY = 0.20    # Guvoh ko'rsatmasi
    DIGITAL_EVIDENCE  = 0.25    # Raqamli dalil
    LEGAL_PRECEDENT   = 0.15    # Huquqiy precedent
    EXPERT_OPINION    = 0.10    # Ekspert xulosasi


class BiasType(Enum):
    """Qarorga ta'sir qilishi mumkin bo'lgan xatolar"""
    CONFIRMATION  = "confirmation"    # Tasdiqlash tarafkashligi
    AVAILABILITY  = "availability"    # Mavjudlik tarafkashligi
    ANCHORING     = "anchoring"       # Tasarruf tarafkashligi
    STEREOTYPING  = "stereotyping"    # Stereotip tarafkashligi


# ─── Ma'lumot modellari ───────────────────────────────────────────────────────

@dataclass
class EvidenceWeight:
    """Bitta dalilning og'irligi va ta'siri"""
    evidence_id: str
    evidence_type: str
    content_summary: str
    weight: float                   # 0.0 - 1.0
    relevance: float                # 0.0 - 1.0
    reliability: float              # 0.0 - 1.0
    supports_verdict: Optional[bool] = None   # True/False/None

    @property
    def score(self) -> float:
        return self.weight * self.relevance * self.reliability


@dataclass
class DecisionFactor:
    """Qarorga ta'sir etuvchi omil"""
    name: str
    category: str                   # legal | factual | contextual
    value: Any
    impact: float                   # -1.0 (salbiy) dan +1.0 (ijobiy) gacha
    confidence: float               # 0.0 - 1.0
    explanation: str                = ""


@dataclass
class BiasCheck:
    """Tarafkashlik tekshiruvi natijasi"""
    bias_type: BiasType
    detected: bool
    severity: float                 # 0.0 - 1.0
    description: str
    mitigation: str                 = ""


@dataclass
class Verdict:
    """Yakuniy qaror"""
    id: str                         = field(default_factory=lambda: str(uuid.uuid4()))
    case_id: str                    = ""
    verdict_type: VerdictType       = VerdictType.INSUFFICIENT
    summary: str                    = ""
    reasoning: str                  = ""
    confidence: float               = 0.0
    evidence_weights: List[EvidenceWeight]  = field(default_factory=list)
    decision_factors: List[DecisionFactor]  = field(default_factory=list)
    bias_checks: List[BiasCheck]    = field(default_factory=list)
    recommendations: List[str]      = field(default_factory=list)
    dissenting_views: List[str]     = field(default_factory=list)   # Qarshi fikrlar
    applicable_laws: List[str]      = field(default_factory=list)
    created_at: float               = field(default_factory=time.time)
    metadata: Dict                  = field(default_factory=dict)

    @property
    def is_final(self) -> bool:
        return self.confidence >= 0.75 and self.verdict_type != VerdictType.INSUFFICIENT

    def to_dict(self) -> dict:
        return {
            "id":              self.id,
            "case_id":         self.case_id,
            "verdict":         self.verdict_type.value,
            "summary":         self.summary,
            "confidence":      round(self.confidence, 3),
            "is_final":        self.is_final,
            "recommendations": self.recommendations,
            "dissenting_views": self.dissenting_views,
            "applicable_laws": self.applicable_laws,
            "created_at":      self.created_at,
        }


# ─── Decision Engine ──────────────────────────────────────────────────────────

class DecisionEngine:
    """
    Barcha tahlil natijalarini birlashtirb yakuniy qaror qabul qiladi.

    Xususiyatlari:
    - Ko'p omilli baholash
    - Tarafkashliklarni aniqlash
    - Qarama-qarshi fikrlarni ko'rib chiqish
    - Ishonch darajasini hisoblash
    - Huquqiy asoslash
    """

    def __init__(self):
        self._verdicts: Dict[str, Verdict] = {}

        # Og'irlik sozlamalari (sozlanadi)
        self._weights = {
            "physical_evidence": 0.30,
            "digital_evidence":  0.25,
            "witness_testimony": 0.20,
            "legal_precedent":   0.15,
            "expert_opinion":    0.10,
        }

        # Minimal dalillar (hukm chiqarish uchun)
        self._min_confidence_for_verdict = 0.60
        self._min_evidence_count         = 2

    # ─── Asosiy qaror qabul qilish ────────────────────────────────────────────

    async def decide(
        self,
        case_id: str,
        reasoning_result:   Dict,
        legal_analysis:     Dict,
        evidence_analysis:  Dict,
        context:            Dict = None,
    ) -> Verdict:
        """
        Barcha tahlillar asosida yakuniy qaror qabul qilish.

        :param case_id:            Ish raqami
        :param reasoning_result:   ReasoningEngine natijasi
        :param legal_analysis:     Huquqiy tahlil natijasi
        :param evidence_analysis:  Dalillar tahlili natijasi
        :param context:            Qo'shimcha kontekst
        :return:                   Yakuniy Verdict
        """
        verdict = Verdict(case_id=case_id)

        # 1. Dalillarni og'irlashtirish
        evidence_weights = self._weight_evidence(evidence_analysis)
        verdict.evidence_weights = evidence_weights

        # 2. Qaror omillarini aniqlash
        factors = self._extract_factors(reasoning_result, legal_analysis, context or {})
        verdict.decision_factors = factors

        # 3. Tarafkashliklarni tekshirish
        bias_checks = self._check_biases(reasoning_result, evidence_analysis)
        verdict.bias_checks = bias_checks

        # 4. Ishonch darajasini hisoblash
        confidence = self._calculate_confidence(evidence_weights, factors, bias_checks)

        # 5. Huquqiy asoslarni qo'shish
        applicable_laws = self._extract_laws(legal_analysis)
        verdict.applicable_laws = applicable_laws

        # 6. Hukm turi
        verdict_type = self._determine_verdict_type(
            confidence       = confidence,
            factors          = factors,
            evidence_count   = len(evidence_weights),
            legal_analysis   = legal_analysis,
        )

        # 7. Tavsiyalar va qarshi fikrlar
        recommendations  = self._generate_recommendations(verdict_type, confidence, bias_checks)
        dissenting_views = self._generate_dissenting_views(factors, evidence_weights)

        # 8. Yakunlash
        verdict.verdict_type     = verdict_type
        verdict.confidence       = confidence
        verdict.recommendations  = recommendations
        verdict.dissenting_views = dissenting_views
        verdict.summary          = self._generate_summary(verdict_type, confidence, applicable_laws)
        verdict.reasoning        = self._generate_reasoning(factors, evidence_weights, legal_analysis)

        self._verdicts[verdict.id] = verdict
        return verdict

    # ─── Og'irlashtirish ─────────────────────────────────────────────────────

    def _weight_evidence(self, evidence_analysis: Dict) -> List[EvidenceWeight]:
        items     = evidence_analysis.get("items", [])
        weighted  = []

        for item in items:
            etype  = item.get("type", "unknown")
            weight = self._weights.get(etype, 0.10)

            ew = EvidenceWeight(
                evidence_id      = item.get("id", str(uuid.uuid4())),
                evidence_type    = etype,
                content_summary  = item.get("summary", ""),
                weight           = weight,
                relevance        = item.get("relevance", 0.7),
                reliability      = item.get("reliability", 0.7),
                supports_verdict = item.get("supports_verdict"),
            )
            weighted.append(ew)

        return sorted(weighted, key=lambda e: e.score, reverse=True)

    # ─── Omillarni ajratish ───────────────────────────────────────────────────

    def _extract_factors(
        self,
        reasoning: Dict,
        legal: Dict,
        context: Dict,
    ) -> List[DecisionFactor]:
        factors = []

        # Fikrlash ishonchi — 0.5 dan yuqori bo'lsa ijobiy ta'sir
        rc = reasoning.get("confidence", 0.5)
        # Agar reasoning past bo'lsa lekin dalillar kuchli bo'lsa, base impact ni ko'tarish
        raw_impact = (rc - 0.5) * 2
        # Kamida 0.1 ijobiy impact berish (dalillar mavjud bo'lganda)
        adjusted_impact = max(raw_impact, 0.1) if rc > 0.3 else raw_impact
        factors.append(DecisionFactor(
            name        = "Mantiqiy xulosa",
            category    = "factual",
            value       = rc,
            impact      = adjusted_impact,
            confidence  = rc,
            explanation = reasoning.get("answer", ""),
        ))

        # Huquqiy muvofiqlik
        legal_score = legal.get("compliance_score", 0.5)
        legal_impact = (legal_score - 0.5) * 2
        # Maqolalar mavjud bo'lsa qo'shimcha ijobiy ta'sir
        if legal.get("applicable_articles"):
            legal_impact = max(legal_impact, 0.1)
        factors.append(DecisionFactor(
            name        = "Huquqiy muvofiqlik",
            category    = "legal",
            value       = legal_score,
            impact      = legal_impact,
            confidence  = 0.9,
            explanation = legal.get("summary", ""),
        ))

        # Dalillar asosida qo'shimcha omil
        violations = legal.get("violations", [])
        if violations:
            factors.append(DecisionFactor(
                name        = "Qonun buzilishi",
                category    = "legal",
                value       = len(violations),
                impact      = min(0.3 * len(violations), 0.6),
                confidence  = 0.85,
                explanation = f"{len(violations)} ta qonun buzilishi aniqlandi",
            ))

        # Kontekst omillari
        if context.get("prior_record"):
            factors.append(DecisionFactor(
                name        = "Oldingi tirik yozuv",
                category    = "contextual",
                value       = context["prior_record"],
                impact      = -0.3,
                confidence  = 0.8,
                explanation = "Shaxsning oldingi huquqiy tarixi mavjud",
            ))

        if context.get("cooperation"):
            factors.append(DecisionFactor(
                name        = "Hamkorlik darajasi",
                category    = "contextual",
                value       = context["cooperation"],
                impact      = 0.2,
                confidence  = 0.7,
                explanation = "Tergov bilan hamkorlik qildi",
            ))

        return factors

    # ─── Tarafkashlik tekshiruvi ──────────────────────────────────────────────

    def _check_biases(self, reasoning: Dict, evidence: Dict) -> List[BiasCheck]:
        checks = []

        # Tasdiqlash tarafkashligi: faqat bir taraflama dalillar
        items     = evidence.get("items", [])
        supports  = sum(1 for i in items if i.get("supports_verdict") is True)
        contra    = sum(1 for i in items if i.get("supports_verdict") is False)
        total     = supports + contra

        if total > 0:
            ratio = supports / total
            if ratio > 0.85:
                checks.append(BiasCheck(
                    bias_type  = BiasType.CONFIRMATION,
                    detected   = True,
                    severity   = ratio - 0.85,
                    description= "Faqat bir tomonga dalillar taqdim etilgan",
                    mitigation = "Qarshi dalillarni ham ko'rib chiqing",
                ))

        # Anchoring: birinchi ma'lumotga ortiqcha tayanish
        if reasoning.get("anchored_to_first", False):
            checks.append(BiasCheck(
                bias_type  = BiasType.ANCHORING,
                detected   = True,
                severity   = 0.3,
                description= "Birinchi ma'lumotga ortiqcha tayanish aniqlandi",
                mitigation = "Barcha dalillarni teng baholang",
            ))

        # Tarafkashlik yo'q
        if not checks:
            checks.append(BiasCheck(
                bias_type  = BiasType.CONFIRMATION,
                detected   = False,
                severity   = 0.0,
                description= "Sezilayotgan tarafkashlik aniqlanmadi",
            ))

        return checks

    # ─── Ishonch hisoblash ────────────────────────────────────────────────────

    def _calculate_confidence(
        self,
        evidence_weights: List[EvidenceWeight],
        factors: List[DecisionFactor],
        bias_checks: List[BiasCheck],
    ) -> float:

        # Dalil balli
        if evidence_weights:
            ev_score = sum(e.score for e in evidence_weights) / len(evidence_weights)
        else:
            ev_score = 0.0

        # Omil balli
        if factors:
            factor_score = sum(
                (f.impact * f.confidence + 1) / 2
                for f in factors
            ) / len(factors)
        else:
            factor_score = 0.5

        # Tarafkashlik jarima
        bias_penalty = sum(
            b.severity * 0.1
            for b in bias_checks
            if b.detected
        )

        # Minimal dalil tekshiruvi
        if len(evidence_weights) < self._min_evidence_count:
            ev_score *= 0.6

        confidence = (ev_score * 0.5 + factor_score * 0.5) - bias_penalty
        return max(0.0, min(1.0, confidence))

    # ─── Hukm turi ────────────────────────────────────────────────────────────

    def _determine_verdict_type(
        self,
        confidence:     float,
        factors:        List[DecisionFactor],
        evidence_count: int,
        legal_analysis: Dict,
    ) -> VerdictType:

        # Yetarli dalil yo'q
        if confidence < self._min_confidence_for_verdict:
            return VerdictType.INSUFFICIENT
        if evidence_count < self._min_evidence_count:
            return VerdictType.INSUFFICIENT

        # Huquqiy asoslar yo'q
        if not legal_analysis.get("applicable_articles"):
            return VerdictType.DISMISSED

        # Ijobiy va salbiy omillar balansini hisoblash
        net_impact = sum(f.impact for f in factors)

        if net_impact > 0.3:
            return VerdictType.GUILTY
        elif net_impact < -0.3:
            return VerdictType.NOT_GUILTY
        else:
            # Chegara holat — ko'proq tahlil kerak
            return VerdictType.SUSPENDED

    # ─── Matnli chiqish ──────────────────────────────────────────────────────

    def _generate_summary(
        self,
        verdict_type: VerdictType,
        confidence:   float,
        laws:         List[str],
    ) -> str:
        labels = {
            VerdictType.GUILTY:       "AYBDOR",
            VerdictType.NOT_GUILTY:   "AYBSIZ",
            VerdictType.INSUFFICIENT: "DALIL YETARLI EMAS",
            VerdictType.SUSPENDED:    "TO'XTATILGAN",
            VerdictType.DISMISSED:    "BEKOR QILINGAN",
            VerdictType.REFERRED:     "YO'NALTIRILGAN",
        }
        label    = labels.get(verdict_type, "NOMA'LUM")
        conf_pct = round(confidence * 100, 1)
        law_str  = ", ".join(laws[:3]) if laws else "qo'llaniluvchi qonun yo'q"
        return f"{label} — Ishonch: {conf_pct}% | Asosiy qonunlar: {law_str}"

    def _generate_reasoning(
        self,
        factors:         List[DecisionFactor],
        evidence_weights: List[EvidenceWeight],
        legal_analysis:  Dict,
    ) -> str:
        lines = ["=== QAROR ASOSLARI ===\n"]
        lines.append("[ DALILLAR ]")
        for ew in evidence_weights[:5]:
            lines.append(f"  • [{ew.evidence_type}] {ew.content_summary[:80]} — Ball: {ew.score:.2f}")

        lines.append("\n[ OMILLAR ]")
        for f in factors:
            sign = "+" if f.impact > 0 else ""
            lines.append(f"  • {f.name}: {sign}{f.impact:.2f} ({f.explanation[:60]})")

        if legal_analysis.get("summary"):
            lines.append(f"\n[ HUQUQIY ASOSLAR ]\n  {legal_analysis['summary'][:200]}")

        return "\n".join(lines)

    def _generate_recommendations(
        self,
        verdict_type: VerdictType,
        confidence:   float,
        bias_checks:  List[BiasCheck],
    ) -> List[str]:
        recs = []

        if verdict_type == VerdictType.INSUFFICIENT:
            recs.append("Qo'shimcha dalillar to'plash tavsiya etiladi")
            recs.append("Guvohlarni qayta so'roq qilish ko'rib chiqilsin")
        elif verdict_type == VerdictType.GUILTY and confidence < 0.8:
            recs.append("Ishonch 80% dan past — apellyatsiya huquqi eslatilsin")
        elif verdict_type == VerdictType.NOT_GUILTY:
            recs.append("Boshqa shubhalanuvchilarni ko'rib chiqish mumkin")

        for b in bias_checks:
            if b.detected and b.mitigation:
                recs.append(f"[Tarafkashlik] {b.mitigation}")

        return recs

    def _generate_dissenting_views(
        self,
        factors:         List[DecisionFactor],
        evidence_weights: List[EvidenceWeight],
    ) -> List[str]:
        views = []
        contra = [e for e in evidence_weights if e.supports_verdict is False]
        if contra:
            views.append(f"{len(contra)} ta qarshi dalil mavjud — ko'rib chiqilishi kerak")

        low_conf_factors = [f for f in factors if f.confidence < 0.5]
        if low_conf_factors:
            views.append(f"{len(low_conf_factors)} ta omil past ishonch bilan baholandi")

        return views

    def _extract_laws(self, legal_analysis: Dict) -> List[str]:
        return legal_analysis.get("applicable_articles", [])

    # ─── Yordamchi ────────────────────────────────────────────────────────────

    def get_verdict(self, verdict_id: str) -> Optional[Verdict]:
        return self._verdicts.get(verdict_id)

    def configure_weights(self, weights: Dict[str, float]):
        """Og'irliklarni sozlash (0.0–1.0, jami 1.0 bo'lishi kerak)"""
        total = sum(weights.values())
        if abs(total - 1.0) > 0.01:
            raise ValueError(f"Og'irliklar jami 1.0 bo'lishi kerak, hozir: {total}")
        self._weights.update(weights)

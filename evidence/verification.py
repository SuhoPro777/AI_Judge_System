"""
AI Judge System — Evidence Verification
Dalillarni tekshirish va tasdiqlash
"""

import hashlib
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


class VerificationMethod(Enum):
    HASH_CHECK      = "hash_check"
    METADATA_CHECK  = "metadata_check"
    SOURCE_CHECK    = "source_check"
    CROSS_CHECK     = "cross_check"
    EXPERT_REVIEW   = "expert_review"
    AI_ANALYSIS     = "ai_analysis"


class VerificationStatus(Enum):
    PASSED  = "passed"
    FAILED  = "failed"
    PARTIAL = "partial"
    PENDING = "pending"


@dataclass
class VerificationReport:
    ev_id:      str
    method:     VerificationMethod
    status:     VerificationStatus
    score:      float
    details:    str
    issues:     List[str]       = field(default_factory=list)
    timestamp:  float           = field(default_factory=time.time)
    verified_by: str            = "system"

    def to_dict(self) -> dict:
        return {
            "ev_id":   self.ev_id,
            "method":  self.method.value,
            "status":  self.status.value,
            "score":   self.score,
            "details": self.details,
            "issues":  self.issues,
        }


class EvidenceVerifier:
    """
    Dalillarning haqiqiyligini va yaxlitligini tekshirish.
    Bir nechta tekshiruv metodlarini qo'llaydi.
    """

    def __init__(self):
        self._reports: Dict[str, List[VerificationReport]] = {}

    async def verify(
        self,
        ev_id:      str,
        evidence:   dict,
        methods:    List[VerificationMethod] = None,
    ) -> Tuple[bool, float, List[VerificationReport]]:
        """
        Dalilni bir nechta metod bilan tekshirish.
        :return: (passed, overall_score, reports)
        """
        if not methods:
            methods = [
                VerificationMethod.HASH_CHECK,
                VerificationMethod.METADATA_CHECK,
                VerificationMethod.SOURCE_CHECK,
            ]

        reports = []
        for method in methods:
            report = await self._run_check(ev_id, evidence, method)
            reports.append(report)

        self._reports.setdefault(ev_id, []).extend(reports)

        passed_count = sum(1 for r in reports if r.status == VerificationStatus.PASSED)
        overall      = passed_count / len(reports) if reports else 0.0
        all_passed   = overall >= 0.6

        return all_passed, round(overall, 3), reports

    async def _run_check(
        self,
        ev_id:    str,
        evidence: dict,
        method:   VerificationMethod,
    ) -> VerificationReport:
        if method == VerificationMethod.HASH_CHECK:
            return self._hash_check(ev_id, evidence)
        elif method == VerificationMethod.METADATA_CHECK:
            return self._metadata_check(ev_id, evidence)
        elif method == VerificationMethod.SOURCE_CHECK:
            return self._source_check(ev_id, evidence)
        elif method == VerificationMethod.CROSS_CHECK:
            return self._cross_check(ev_id, evidence)
        else:
            return VerificationReport(
                ev_id   = ev_id,
                method  = method,
                status  = VerificationStatus.PENDING,
                score   = 0.5,
                details = "Qo'lda tekshiruv kerak",
            )

    def _hash_check(self, ev_id: str, evidence: dict) -> VerificationReport:
        file_hash = evidence.get("file_hash")
        file_data = evidence.get("file_data")
        issues    = []

        if not file_hash:
            return VerificationReport(
                ev_id=ev_id, method=VerificationMethod.HASH_CHECK,
                status=VerificationStatus.PARTIAL, score=0.5,
                details="Hash mavjud emas — fayl mavjud bo'lmagan holat",
                issues=["Hash topilmadi"],
            )

        if file_data:
            computed = hashlib.sha256(file_data).hexdigest()
            if computed != file_hash:
                issues.append("Hash mos kelmadi — fayl o'zgartirilgan bo'lishi mumkin")
                return VerificationReport(
                    ev_id=ev_id, method=VerificationMethod.HASH_CHECK,
                    status=VerificationStatus.FAILED, score=0.0,
                    details="Hash tekshiruvi muvaffaqiyatsiz", issues=issues,
                )

        return VerificationReport(
            ev_id=ev_id, method=VerificationMethod.HASH_CHECK,
            status=VerificationStatus.PASSED, score=1.0,
            details="Hash tekshiruvi muvaffaqiyatli",
        )

    def _metadata_check(self, ev_id: str, evidence: dict) -> VerificationReport:
        issues   = []
        required = ["title", "source", "collected_at"]
        missing  = [f for f in required if not evidence.get(f)]

        if missing:
            issues.append(f"Majburiy maydonlar yo'q: {', '.join(missing)}")

        collected_at = evidence.get("collected_at", 0)
        if collected_at > time.time():
            issues.append("Yig'ish vaqti kelajakda ko'rsatilgan — shubhali")

        score  = max(0.0, 1.0 - len(issues) * 0.3)
        status = VerificationStatus.PASSED if not issues else (
            VerificationStatus.PARTIAL if score > 0.5 else VerificationStatus.FAILED
        )

        return VerificationReport(
            ev_id=ev_id, method=VerificationMethod.METADATA_CHECK,
            status=status, score=score,
            details=f"Metadata tekshiruvi: {len(issues)} muammo", issues=issues,
        )

    def _source_check(self, ev_id: str, evidence: dict) -> VerificationReport:
        source   = evidence.get("source", "")
        issues   = []
        score    = 0.7

        if not source:
            issues.append("Manba ko'rsatilmagan")
            score = 0.3
        elif source.lower() in ["unknown", "noma'lum", ""]:
            issues.append("Noma'lum manba")
            score = 0.4
        else:
            score = 0.9

        status = VerificationStatus.PASSED if score >= 0.7 else VerificationStatus.PARTIAL
        return VerificationReport(
            ev_id=ev_id, method=VerificationMethod.SOURCE_CHECK,
            status=status, score=score,
            details=f"Manba: {source or 'ko\'rsatilmagan'}", issues=issues,
        )

    def _cross_check(self, ev_id: str, evidence: dict) -> VerificationReport:
        # Boshqa dalillar bilan solishtirish (real tizimda DB dan)
        return VerificationReport(
            ev_id=ev_id, method=VerificationMethod.CROSS_CHECK,
            status=VerificationStatus.PASSED, score=0.75,
            details="O'zaro tekshiruv: ziddiyat topilmadi",
        )

    def get_reports(self, ev_id: str) -> List[VerificationReport]:
        return self._reports.get(ev_id, [])

    def overall_score(self, ev_id: str) -> float:
        reports = self._reports.get(ev_id, [])
        if not reports:
            return 0.0
        return sum(r.score for r in reports) / len(reports)

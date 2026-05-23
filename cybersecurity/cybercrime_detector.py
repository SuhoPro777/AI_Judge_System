"""
AI Judge System — Cybercrime Detector
Kiberjinoyatlarni aniqlash va tahlil qilish
"""

import re
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class CyberAttackType(Enum):
    PHISHING        = "phishing"
    RANSOMWARE      = "ransomware"
    DDoS            = "ddos"
    SQL_INJECTION   = "sql_injection"
    XSS             = "xss"
    MAN_IN_MIDDLE   = "mitm"
    SOCIAL_ENG      = "social_engineering"
    DATA_BREACH     = "data_breach"
    MALWARE         = "malware"
    INSIDER_THREAT  = "insider_threat"
    UNKNOWN         = "unknown"


@dataclass
class CyberIndicator:
    ioc_type:    str             # ip | domain | hash | url | email
    value:       str
    confidence:  float
    attack_type: CyberAttackType
    severity:    str             # low | medium | high | critical
    source:      str             = "analysis"


@dataclass
class CyberAnalysisResult:
    case_id:      str
    attack_types: List[CyberAttackType]
    indicators:   List[CyberIndicator]
    severity:     str
    confidence:   float
    timeline:     List[dict]
    affected:     List[str]
    recommendations: List[str]
    duration_ms:  float

    def to_dict(self) -> dict:
        return {
            "case_id":    self.case_id,
            "attacks":    [a.value for a in self.attack_types],
            "ioc_count":  len(self.indicators),
            "severity":   self.severity,
            "confidence": self.confidence,
            "recommendations": self.recommendations,
        }


class CybercrimeDetector:
    """
    Kiberjinoyat belgilarini aniqlash va tasniflashtirish.
    Log fayllar, tarmoq ma'lumotlari va kodlarni tahlil qiladi.
    """

    IOC_PATTERNS = {
        "ip":     r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
        "domain": r'\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,}\b',
        "email":  r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        "hash_md5":  r'\b[a-fA-F0-9]{32}\b',
        "hash_sha256": r'\b[a-fA-F0-9]{64}\b',
        "url":    r'https?://[^\s<>"\']+',
    }

    ATTACK_SIGNATURES = {
        CyberAttackType.SQL_INJECTION: [
            "' OR '1'='1", "UNION SELECT", "DROP TABLE", "--", "/*", "xp_cmdshell"
        ],
        CyberAttackType.XSS: [
            "<script>", "javascript:", "onerror=", "onload=", "eval("
        ],
        CyberAttackType.PHISHING: [
            "verify your account", "click here immediately", "account suspended",
            "hisobingizni tasdiqlang", "дарнось перейдите"
        ],
        CyberAttackType.RANSOMWARE: [
            ".locked", ".encrypted", "YOUR FILES ARE ENCRYPTED", "bitcoin", "ransom"
        ],
    }

    def __init__(self):
        pass

    async def analyze(
        self,
        text_data:    str     = "",
        log_data:     str     = "",
        network_data: dict    = None,
        case_id:      str     = None,
    ) -> CyberAnalysisResult:
        start   = time.time()
        case_id = case_id or str(uuid.uuid4())

        combined = f"{text_data} {log_data}"

        # IOC aniqlash
        indicators = self._extract_iocs(combined)

        # Hujum turini aniqlash
        attack_types = self._detect_attack_types(combined)

        # Og'irlik
        severity = self._compute_severity(attack_types, indicators)
        confidence = min(0.95, 0.4 + len(indicators) * 0.08 + len(attack_types) * 0.1)

        return CyberAnalysisResult(
            case_id      = case_id,
            attack_types = attack_types or [CyberAttackType.UNKNOWN],
            indicators   = indicators,
            severity     = severity,
            confidence   = round(confidence, 3),
            timeline     = [],
            affected     = self._extract_affected(combined),
            recommendations = self._recommend(attack_types, severity),
            duration_ms  = (time.time() - start) * 1000,
        )

    def _extract_iocs(self, text: str) -> List[CyberIndicator]:
        indicators = []
        for ioc_type, pattern in self.IOC_PATTERNS.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in set(matches):
                indicators.append(CyberIndicator(
                    ioc_type   = ioc_type,
                    value      = match,
                    confidence = 0.85,
                    attack_type = CyberAttackType.UNKNOWN,
                    severity   = "medium",
                ))
        return indicators[:50]

    def _detect_attack_types(self, text: str) -> List[CyberAttackType]:
        detected = []
        text_lower = text.lower()
        for attack, sigs in self.ATTACK_SIGNATURES.items():
            if any(s.lower() in text_lower for s in sigs):
                detected.append(attack)
        return detected

    def _compute_severity(self, attacks: List[CyberAttackType], iocs: List[CyberIndicator]) -> str:
        if CyberAttackType.RANSOMWARE in attacks:
            return "critical"
        if len(attacks) >= 3 or len(iocs) >= 20:
            return "high"
        if attacks or len(iocs) >= 5:
            return "medium"
        return "low"

    def _extract_affected(self, text: str) -> List[str]:
        # IP va domain larni affected sifatida qaytarish
        ips = re.findall(self.IOC_PATTERNS["ip"], text)[:5]
        return ips

    def _recommend(self, attacks: List[CyberAttackType], severity: str) -> List[str]:
        recs = ["Barcha dalillarni saqlang va zanjirni saqlang"]
        if CyberAttackType.RANSOMWARE in attacks:
            recs.append("Tizimni izolyatsiya qiling — tarmoqdan uzing")
        if CyberAttackType.DATA_BREACH in attacks:
            recs.append("Ta'sirlangan foydalanuvchilarni xabardor qiling")
        if severity in ("high", "critical"):
            recs.append("Kiberjinoyatlar bo'limiga xabar bering")
        recs.append("Forensik tahlil uchun disk imajini oling")
        return recs

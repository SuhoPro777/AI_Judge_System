"""
AI Judge System — Evidence Manager
Dalillarni to'plash, saqlash va boshqarish
"""

import hashlib
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class EvidenceType(Enum):
    PHYSICAL    = "physical"       # Moddiy dalil
    DIGITAL     = "digital"        # Raqamli dalil
    TESTIMONY   = "testimony"      # Ko'rsatma
    DOCUMENT    = "document"       # Hujjat
    AUDIO       = "audio"          # Audio yozuv
    VIDEO       = "video"          # Video yozuv
    IMAGE       = "image"          # Rasm
    FORENSIC    = "forensic"       # Kriminalistik dalil
    FINANCIAL   = "financial"      # Moliyaviy hujjat


class EvidenceStatus(Enum):
    COLLECTED  = "collected"
    PROCESSING = "processing"
    VERIFIED   = "verified"
    REJECTED   = "rejected"
    DISPUTED   = "disputed"


@dataclass
class Evidence:
    id:           str
    case_id:      str
    ev_type:      EvidenceType
    title:        str
    description:  str
    source:       str
    status:       EvidenceStatus     = EvidenceStatus.COLLECTED
    confidence:   float              = 0.7
    relevance:    float              = 0.7
    reliability:  float              = 0.7
    file_path:    Optional[str]     = None
    file_hash:    Optional[str]     = None
    collected_at: float              = field(default_factory=time.time)
    collected_by: str                = "system"
    chain:        List[Dict]         = field(default_factory=list)   # Chain of custody
    metadata:     Dict               = field(default_factory=dict)
    tags:         List[str]          = field(default_factory=list)
    supports_verdict: Optional[bool] = None

    @property
    def score(self) -> float:
        return self.confidence * self.relevance * self.reliability

    def to_dict(self) -> dict:
        return {
            "id":              self.id,
            "case_id":         self.case_id,
            "type":            self.ev_type.value,
            "title":           self.title,
            "description":     self.description,
            "status":          self.status.value,
            "confidence":      self.confidence,
            "relevance":       self.relevance,
            "reliability":     self.reliability,
            "score":           round(self.score, 3),
            "supports_verdict": self.supports_verdict,
            "collected_at":    self.collected_at,
        }


class EvidenceManager:
    """
    Dalillarni to'liq boshqarish tizimi.
    Qo'shish, tekshirish, zanjir saqlash.
    """

    def __init__(self):
        self._evidence:    Dict[str, Evidence] = {}
        self._case_index:  Dict[str, List[str]] = {}

    def add(
        self,
        case_id:     str,
        ev_type:     EvidenceType,
        title:       str,
        description: str,
        source:      str,
        confidence:  float        = 0.7,
        relevance:   float        = 0.7,
        reliability: float        = 0.7,
        file_data:   bytes        = None,
        collected_by: str         = "system",
        tags:        List[str]    = None,
        supports_verdict: Optional[bool] = None,
        metadata:    dict         = None,
    ) -> Evidence:
        ev = Evidence(
            id            = str(uuid.uuid4()),
            case_id       = case_id,
            ev_type       = ev_type,
            title         = title,
            description   = description,
            source        = source,
            confidence    = confidence,
            relevance     = relevance,
            reliability   = reliability,
            collected_by  = collected_by,
            tags          = tags or [],
            supports_verdict = supports_verdict,
            metadata      = metadata or {},
        )

        if file_data:
            ev.file_hash = hashlib.sha256(file_data).hexdigest()

        # Chain of custody boshlash
        ev.chain.append({
            "event":     "collected",
            "by":        collected_by,
            "timestamp": time.time(),
            "note":      "Dastlabki yig'ish",
        })

        self._evidence[ev.id] = ev
        self._case_index.setdefault(case_id, []).append(ev.id)
        return ev

    def get(self, ev_id: str) -> Optional[Evidence]:
        return self._evidence.get(ev_id)

    def get_by_case(
        self,
        case_id:  str,
        ev_type:  EvidenceType  = None,
        status:   EvidenceStatus = None,
        min_score: float        = 0.0,
    ) -> List[Evidence]:
        ids    = self._case_index.get(case_id, [])
        result = [self._evidence[i] for i in ids if i in self._evidence]
        if ev_type:
            result = [e for e in result if e.ev_type == ev_type]
        if status:
            result = [e for e in result if e.status == status]
        if min_score > 0:
            result = [e for e in result if e.score >= min_score]
        return sorted(result, key=lambda e: e.score, reverse=True)

    def verify(self, ev_id: str, verified_by: str, note: str = "") -> bool:
        ev = self._evidence.get(ev_id)
        if not ev:
            return False
        ev.status = EvidenceStatus.VERIFIED
        ev.chain.append({
            "event":     "verified",
            "by":        verified_by,
            "timestamp": time.time(),
            "note":      note,
        })
        return True

    def reject(self, ev_id: str, rejected_by: str, reason: str = "") -> bool:
        ev = self._evidence.get(ev_id)
        if not ev:
            return False
        ev.status = EvidenceStatus.REJECTED
        ev.chain.append({
            "event":     "rejected",
            "by":        rejected_by,
            "timestamp": time.time(),
            "note":      reason,
        })
        return True

    def transfer(self, ev_id: str, to: str, note: str = ""):
        """Dalilni boshqa shaxsga o'tkazish (chain of custody)"""
        ev = self._evidence.get(ev_id)
        if ev:
            ev.chain.append({
                "event":     "transferred",
                "to":        to,
                "timestamp": time.time(),
                "note":      note,
            })

    def analyze_case_evidence(self, case_id: str) -> dict:
        """Ish dalillarining umumiy tahlili"""
        items   = self.get_by_case(case_id)
        total   = len(items)
        if total == 0:
            return {"total": 0, "avg_score": 0, "items": []}

        verified    = [e for e in items if e.status == EvidenceStatus.VERIFIED]
        supporting  = [e for e in items if e.supports_verdict is True]
        contra      = [e for e in items if e.supports_verdict is False]
        avg_score   = sum(e.score for e in items) / total

        return {
            "total":          total,
            "verified_count": len(verified),
            "supporting":     len(supporting),
            "contradicting":  len(contra),
            "avg_score":      round(avg_score, 3),
            "items":          [e.to_dict() for e in items],
        }

    def stats(self) -> dict:
        types: Dict[str, int] = {}
        for e in self._evidence.values():
            k = e.ev_type.value
            types[k] = types.get(k, 0) + 1
        return {"total": len(self._evidence), "by_type": types, "cases": len(self._case_index)}

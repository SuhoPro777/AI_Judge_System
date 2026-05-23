"""
AI Judge System — Chain of Custody
Dalillar zanjirini kuzatish va tasdiqlash
"""

import hashlib
import json
import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class CustodyEvent:
    id:        str   = field(default_factory=lambda: str(uuid.uuid4()))
    ev_id:     str   = ""
    action:    str   = ""        # collected | transferred | analyzed | stored | presented
    actor:     str   = ""        # Kim bajargan
    location:  str   = ""
    timestamp: float = field(default_factory=time.time)
    note:      str   = ""
    hash_before: Optional[str] = None
    hash_after:  Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id":        self.id,
            "ev_id":     self.ev_id,
            "action":    self.action,
            "actor":     self.actor,
            "location":  self.location,
            "timestamp": self.timestamp,
            "note":      self.note,
        }


class ChainOfCustody:
    """
    Dalillar zanjiri — kim, qachon, qayerda ushlab turganligi.
    Sud amaliyotida muhim: zanjir uzilsa dalil bekor bo'ladi.
    """

    def __init__(self):
        self._chains: Dict[str, List[CustodyEvent]] = {}

    def start(self, ev_id: str, collected_by: str, location: str, note: str = "") -> CustodyEvent:
        event = CustodyEvent(
            ev_id    = ev_id,
            action   = "collected",
            actor    = collected_by,
            location = location,
            note     = note or "Dastlabki yig'ish",
        )
        self._chains.setdefault(ev_id, []).append(event)
        return event

    def add_event(
        self,
        ev_id:    str,
        action:   str,
        actor:    str,
        location: str   = "",
        note:     str   = "",
        file_data: bytes = None,
    ) -> CustodyEvent:
        event = CustodyEvent(
            ev_id    = ev_id,
            action   = action,
            actor    = actor,
            location = location,
            note     = note,
        )
        if file_data:
            event.hash_after = hashlib.sha256(file_data).hexdigest()

        self._chains.setdefault(ev_id, []).append(event)
        return event

    def get_chain(self, ev_id: str) -> List[CustodyEvent]:
        return self._chains.get(ev_id, [])

    def verify_integrity(self, ev_id: str) -> dict:
        """Zanjir yaxlitligini tekshirish"""
        chain   = self._chains.get(ev_id, [])
        broken  = False
        gaps    = []

        if not chain:
            return {"intact": False, "reason": "Zanjir mavjud emas"}

        # Davomiylikni tekshirish
        for i in range(1, len(chain)):
            gap = chain[i].timestamp - chain[i-1].timestamp
            if gap > 86400 * 7:   # 1 haftadan ko'p bo'shliq
                gaps.append(f"Bo'shliq: {chain[i-1].action} → {chain[i].action} ({gap/3600:.0f} soat)")
                broken = True

        # Hash tekshiruvi
        for event in chain:
            if event.hash_before and event.hash_after:
                if event.hash_before != event.hash_after:
                    broken = True
                    gaps.append(f"Hash o'zgardi: {event.action} paytida")

        return {
            "ev_id":      ev_id,
            "intact":     not broken,
            "events":     len(chain),
            "gaps":       gaps,
            "first_event": chain[0].action if chain else None,
            "last_event":  chain[-1].action if chain else None,
        }

    def export(self, ev_id: str) -> str:
        chain = self.get_chain(ev_id)
        return json.dumps([e.to_dict() for e in chain], ensure_ascii=False, indent=2)

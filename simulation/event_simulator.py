"""
AI Judge System — Event Simulator
Voqeani qayta simulatsiya qilish
"""
import time, uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional

@dataclass
class SimulatedEvent:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    timestamp: float = 0.0
    actors: List[str] = field(default_factory=list)
    location: str = ""
    description: str = ""
    probability: float = 1.0

@dataclass
class EventSimulationResult:
    scenario: str
    events: List[SimulatedEvent]
    consistent: bool
    inconsistencies: List[str]
    confidence: float
    duration_ms: float

    def to_dict(self) -> dict:
        return {
            "scenario": self.scenario,
            "events": len(self.events),
            "consistent": self.consistent,
            "inconsistencies": self.inconsistencies,
            "confidence": self.confidence,
        }

class EventSimulator:
    """Voqeani turli stsenariylar bo'yicha simulatsiya qilish"""

    async def simulate(
        self,
        scenario: str,
        evidence: List[dict],
        constraints: List[str] = None,
    ) -> EventSimulationResult:
        start = time.time()
        events = []
        inconsistencies = []

        for i, ev in enumerate(evidence):
            events.append(SimulatedEvent(
                name=ev.get("title", f"Voqea {i+1}"),
                timestamp=ev.get("timestamp", i * 300.0),
                description=ev.get("content", ""),
                probability=ev.get("confidence", 0.7),
            ))

        events.sort(key=lambda e: e.timestamp)

        for i in range(1, len(events)):
            gap = events[i].timestamp - events[i-1].timestamp
            if gap < 0:
                inconsistencies.append(f"Vaqt ziddiyati: {events[i-1].name} → {events[i].name}")

        consistent = len(inconsistencies) == 0
        confidence = 0.8 if consistent else max(0.3, 0.8 - len(inconsistencies) * 0.15)

        return EventSimulationResult(
            scenario=scenario,
            events=events,
            consistent=consistent,
            inconsistencies=inconsistencies,
            confidence=confidence,
            duration_ms=(time.time() - start) * 1000,
        )

    async def test_alibi(self, alibi: dict, evidence: List[dict]) -> dict:
        claimed_location = alibi.get("location", "")
        claimed_time_start = alibi.get("time_start", 0)
        claimed_time_end = alibi.get("time_end", 0)
        conflicts = []

        for ev in evidence:
            ev_time = ev.get("timestamp", 0)
            ev_loc  = ev.get("location", "")
            if claimed_time_start <= ev_time <= claimed_time_end:
                if ev_loc and ev_loc != claimed_location:
                    conflicts.append(f"{ev.get('title','Dalil')} joylashuvi mos kelmadi")

        return {
            "alibi_consistent": len(conflicts) == 0,
            "conflicts": conflicts,
            "confidence": 0.85 if not conflicts else 0.3,
        }

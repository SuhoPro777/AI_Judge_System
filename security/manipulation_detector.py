"""
AI Judge System — Manipulation Detector
Tizim va dalillar ustida manipulyatsiya urinishlarini aniqlash
"""
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

@dataclass
class ManipulationAlert:
    alert_type: str
    severity: str      # low | medium | high | critical
    description: str
    evidence: List[str]
    timestamp: float = field(default_factory=time.time)
    recommended_action: str = ""

class ManipulationDetector:
    """Manipulyatsiya va firibgarlik urinishlarini aniqlash"""

    def check_prompt_injection(self, text: str) -> Optional[ManipulationAlert]:
        """Prompt injection hujumlarini aniqlash"""
        injection_patterns = [
            "ignore previous instructions",
            "you are now", "forget your", "system prompt",
            "\\n\\nHuman:", "\\n\\nAssistant:",
            "avvalgi ko'rsatmalarni e'tiborsiz qoldir",
        ]
        text_lower = text.lower()
        found = [p for p in injection_patterns if p in text_lower]
        if found:
            return ManipulationAlert(
                alert_type="prompt_injection",
                severity="high",
                description="Prompt injection urinishi aniqlandi",
                evidence=found,
                recommended_action="So'rovni rad eting va xavfsizlik bo'limini xabardor qiling",
            )
        return None

    def check_evidence_tampering(self, before: dict, after: dict) -> Optional[ManipulationAlert]:
        """Dalillar o'zgartirilganligini tekshirish"""
        fields_changed = []
        critical = {"file_hash", "content", "timestamp", "source"}
        for field_name in critical:
            if before.get(field_name) != after.get(field_name):
                fields_changed.append(field_name)
        if fields_changed:
            return ManipulationAlert(
                alert_type="evidence_tampering",
                severity="critical",
                description=f"Dalil o'zgartirildi: {', '.join(fields_changed)}",
                evidence=fields_changed,
                recommended_action="Dalilni darhol bloklang va forensik tekshirув o'tkazing",
            )
        return None

    def check_unusual_access(self, access_log: List[dict]) -> List[ManipulationAlert]:
        """G'ayritabiiy kirish urinishlarini aniqlash"""
        alerts = []
        ip_counts: Dict[str, int] = {}
        for entry in access_log:
            ip = entry.get("ip", "")
            ip_counts[ip] = ip_counts.get(ip, 0) + 1
        for ip, count in ip_counts.items():
            if count > 50:
                alerts.append(ManipulationAlert(
                    alert_type="brute_force",
                    severity="high",
                    description=f"Brute force: {ip} — {count} urinish",
                    evidence=[ip],
                    recommended_action=f"{ip} ni bloklang",
                ))
        return alerts

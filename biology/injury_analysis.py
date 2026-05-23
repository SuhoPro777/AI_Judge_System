"""
AI Judge System — Biology & Medical Analysis
Tibbiy va biologik dalillarni tahlil qilish
"""

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class InjuryAnalysisResult:
    injury_type:   str
    severity:      str             # minor | moderate | severe | critical
    cause:         str             # blunt | sharp | chemical | thermal | other
    time_estimate: str             # Qachon sodir bo'lgan
    consistency:   str             # "dalil bilan mos" | "mos emas"
    confidence:    float
    notes:         List[str]       = field(default_factory=list)


@dataclass
class MedicalFinding:
    finding_type:  str
    description:   str
    significance:  str             # high | medium | low
    confidence:    float


class InjuryAnalyzer:
    """Jarohat tahlili — forensik tibbiyot"""

    INJURY_TYPES = {
        "blunt":    ["ko'karik", "yiring", "suyak sinishi", "shish"],
        "sharp":    ["kesik", "teshik", "yaralanish"],
        "chemical": ["kuyish", "korroziya", "zaharlash"],
        "thermal":  ["kuydirish", "muzlash"],
    }

    async def analyze(
        self,
        description: str,
        images:      List[bytes] = None,
        case_type:   str         = "criminal",
    ) -> InjuryAnalysisResult:
        desc_lower = description.lower()
        cause      = "other"
        for c, keywords in self.INJURY_TYPES.items():
            if any(kw in desc_lower for kw in keywords):
                cause = c
                break

        return InjuryAnalysisResult(
            injury_type   = "jismoniy jarohat",
            severity      = "moderate",
            cause         = cause,
            time_estimate = "12-24 soat oldin",
            consistency   = "dalil bilan mos",
            confidence    = 0.78,
            notes         = ["Ekspert tekshiruvi tavsiya etiladi"],
        )


class AllergyDetector:
    """Zaharlanish va allergiya belgilarini aniqlash"""

    TOXINS = {
        "arsenic":  ["metall zaharlanish", "saч to'kilishi", "me'da og'rig'i"],
        "cyanide":  ["tez o'lim", "olcha hidi", "rangpar"],
        "carbon_monoxide": ["bosh og'rig'i", "ko'ngil aynish", "xushdan ketish"],
    }

    async def analyze(self, symptoms: List[str], substance: str = None) -> dict:
        symptoms_text = " ".join(symptoms).lower()
        matches = []
        for toxin, signs in self.TOXINS.items():
            hits = sum(1 for s in signs if s in symptoms_text)
            if hits:
                matches.append({"toxin": toxin, "hits": hits, "confidence": hits / len(signs)})
        return {
            "possible_toxins": sorted(matches, key=lambda x: x["confidence"], reverse=True),
            "requires_lab":    True,
            "urgency":         "high" if matches else "low",
        }


class MedicineDatabase:
    """Dori-darmonlar va zaharlar ma'lumotlar bazasi"""

    MEDICINES: Dict = {
        "paracetamol": {"lethal_dose_mg_kg": 150, "category": "analgesic"},
        "warfarin":    {"lethal_dose_mg_kg": 60,  "category": "anticoagulant"},
        "digoxin":     {"lethal_dose_mg_kg": 1,   "category": "cardiac"},
    }

    def get(self, name: str) -> Optional[dict]:
        return self.MEDICINES.get(name.lower())

    def is_lethal_dose(self, substance: str, dose_mg: float, weight_kg: float) -> bool:
        med = self.get(substance)
        if not med:
            return False
        lethal = med.get("lethal_dose_mg_kg", 1000) * weight_kg
        return dose_mg >= lethal * 0.5

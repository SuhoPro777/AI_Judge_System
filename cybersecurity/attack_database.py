"""AI Judge System — Attack Database"""
from typing import Dict, List, Optional

ATTACK_DB: Dict[str, dict] = {
    "CVE-2021-44228": {"name": "Log4Shell", "severity": "critical", "cvss": 10.0},
    "CVE-2017-0144":  {"name": "EternalBlue", "severity": "critical", "cvss": 9.3},
    "CVE-2020-1472":  {"name": "Zerologon", "severity": "critical", "cvss": 10.0},
}

class AttackDatabase:
    def lookup(self, cve_id: str) -> Optional[dict]:
        return ATTACK_DB.get(cve_id.upper())
    def search(self, query: str) -> List[dict]:
        q = query.lower()
        return [{"cve": k, **v} for k, v in ATTACK_DB.items() if q in v.get("name","").lower()]
    def stats(self) -> dict:
        return {"total": len(ATTACK_DB), "critical": sum(1 for v in ATTACK_DB.values() if v.get("severity")=="critical")}

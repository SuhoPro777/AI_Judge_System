"""
AI Judge System — Similarity Finder
O'xshash ish va hodisalarni topish
"""
from dataclasses import dataclass, field
from typing import List

@dataclass
class SimilarCase:
    case_id: str
    title: str
    similarity: float
    outcome: str
    key_factors: List[str] = field(default_factory=list)

class SimilarityFinder:
    """Mavjud ishlar orasidan o'xshashlarini topish"""
    def __init__(self):
        self._cases: List[dict] = []

    def add_case(self, case_id: str, title: str, features: List[str], outcome: str):
        self._cases.append({"id": case_id, "title": title, "features": features, "outcome": outcome})

    async def find_similar(self, features: List[str], top_k: int = 5) -> List[SimilarCase]:
        results = []
        feat_set = set(f.lower() for f in features)
        for case in self._cases:
            case_feats = set(f.lower() for f in case["features"])
            inter = feat_set & case_feats
            union = feat_set | case_feats
            sim = len(inter) / len(union) if union else 0.0
            if sim > 0.1:
                results.append(SimilarCase(
                    case_id=case["id"], title=case["title"],
                    similarity=round(sim, 3), outcome=case["outcome"],
                    key_factors=list(inter)[:5],
                ))
        return sorted(results, key=lambda r: r.similarity, reverse=True)[:top_k]

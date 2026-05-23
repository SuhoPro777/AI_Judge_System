"""
AI Judge System — Probability Engine
Dalillar asosida ehtimollikni hisoblash (Bayes teoremasi)
"""

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class ProbabilityResult:
    hypothesis:   str
    prior:        float          # Oldingi ehtimollik
    likelihood:   float          # Dalillar ehtimolligi
    posterior:    float          # Yangilangan ehtimollik (Bayes)
    confidence:   float
    evidence_impact: List[dict]  = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "hypothesis":  self.hypothesis,
            "prior":       round(self.prior, 4),
            "likelihood":  round(self.likelihood, 4),
            "posterior":   round(self.posterior, 4),
            "confidence":  round(self.confidence, 4),
        }


class ProbabilityEngine:
    """
    Bayes teoremasi asosida ehtimollikni hisoblash.

    P(H|E) = P(E|H) * P(H) / P(E)

    H = Gipoteza (masalan, "aybdor")
    E = Dalillar
    """

    def __init__(self, default_prior: float = 0.5):
        self.default_prior = default_prior

    def bayes_update(
        self,
        prior:      float,
        likelihood:  float,
        likelihood_neg: float,
    ) -> float:
        """
        Bayes yangilash formulasi.
        P(H|E) = P(E|H)*P(H) / [P(E|H)*P(H) + P(E|¬H)*P(¬H)]
        """
        p_h      = prior
        p_not_h  = 1.0 - prior
        numerator   = likelihood * p_h
        denominator = numerator + likelihood_neg * p_not_h
        if denominator == 0:
            return prior
        return numerator / denominator

    def compute(
        self,
        hypothesis:  str,
        evidence_list: List[dict],
        prior:       float = None,
    ) -> ProbabilityResult:
        """
        Ko'p dalil asosida ehtimollikni hisoblash.
        Har bir dalil ketma-ket Bayes yangilanishini qo'llaydi.
        """
        current_prob = prior if prior is not None else self.default_prior
        impacts      = []

        for ev in evidence_list:
            old_prob     = current_prob
            supports     = ev.get("supports_verdict", True)
            reliability  = ev.get("reliability", 0.7)
            relevance    = ev.get("relevance",   0.7)

            # Dalilning kuchi
            strength = reliability * relevance

            if supports:
                # Gipotezani qo'llaydigan dalil
                likelihood     = 0.5 + strength * 0.4    # 0.5 - 0.9
                likelihood_neg = 0.5 - strength * 0.3    # 0.5 - 0.2
            else:
                # Gipotezaga qarshi dalil
                likelihood     = 0.5 - strength * 0.4    # 0.5 - 0.1
                likelihood_neg = 0.5 + strength * 0.3    # 0.5 - 0.8

            current_prob = self.bayes_update(current_prob, likelihood, likelihood_neg)
            current_prob = max(0.01, min(0.99, current_prob))

            impacts.append({
                "evidence":  ev.get("title", ev.get("description", "")[:40]),
                "supports":  supports,
                "strength":  round(strength, 3),
                "prob_before": round(old_prob, 4),
                "prob_after":  round(current_prob, 4),
                "delta":     round(current_prob - old_prob, 4),
            })

        # Ishonch darajasi: yig'ilgan dalillar kuchiga asoslanadi
        n       = len(evidence_list)
        conf    = min(0.95, 0.3 + n * 0.1) if n > 0 else 0.3

        likelihood_avg = sum(
            ev.get("reliability", 0.7) * ev.get("relevance", 0.7)
            for ev in evidence_list
        ) / n if n > 0 else 0.5

        return ProbabilityResult(
            hypothesis      = hypothesis,
            prior           = prior or self.default_prior,
            likelihood      = round(likelihood_avg, 4),
            posterior       = round(current_prob, 4),
            confidence      = round(conf, 4),
            evidence_impact = impacts,
        )

    def likelihood_ratio(self, true_positive: float, false_positive: float) -> float:
        """
        Likelihood ratio (LR) — forensik statistikada ishlatiladi.
        LR > 10: kuchli dalil, LR > 100: juda kuchli dalil
        """
        if false_positive == 0:
            return float('inf')
        return true_positive / false_positive

    def interpret_lr(self, lr: float) -> str:
        """Likelihood ratio talqini"""
        if lr >= 100:  return "Juda kuchli dalil"
        if lr >= 10:   return "Kuchli dalil"
        if lr >= 3:    return "O'rtacha dalil"
        if lr >= 1:    return "Kuchsiz dalil"
        if lr >= 0.33: return "Qarshi kuchsiz dalil"
        if lr >= 0.1:  return "Qarshi kuchli dalil"
        return "Qarshi juda kuchli dalil"

    def minimum_evidence_for_verdict(
        self,
        target_probability: float = 0.95,
        avg_evidence_strength: float = 0.75,
    ) -> int:
        """Kerakli minimal dalillar soni (taxminiy)"""
        prob  = self.default_prior
        count = 0
        while prob < target_probability and count < 50:
            likelihood     = 0.5 + avg_evidence_strength * 0.4
            likelihood_neg = 0.5 - avg_evidence_strength * 0.3
            prob  = self.bayes_update(prob, likelihood, likelihood_neg)
            count += 1
        return count

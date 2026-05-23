"""
AI Judge System — Social Analyzer
Ijtimoiy tarmoq ma'lumotlarini tahlil qilish
"""

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .collector import SocialPost, Platform


@dataclass
class NetworkNode:
    user_id:   str
    username:  str
    platform:  str
    centrality: float = 0.0    # Tarmoqdagi ahamiyati


@dataclass
class SocialAnalysisResult:
    subject:      str
    platforms:    List[str]
    total_posts:  int
    sentiment:    str             # positive | negative | neutral
    sentiment_score: float        # -1.0 to 1.0
    key_topics:   List[str]
    timeline:     List[dict]
    risk_score:   float
    connections:  List[NetworkNode]
    evidence_posts: List[SocialPost]
    duration_ms:  float

    def to_dict(self) -> dict:
        return {
            "subject":       self.subject,
            "total_posts":   self.total_posts,
            "sentiment":     self.sentiment,
            "sentiment_score": self.sentiment_score,
            "key_topics":    self.key_topics,
            "risk_score":    round(self.risk_score, 3),
            "evidence_count": len(self.evidence_posts),
        }


class SocialAnalyzer:
    """
    Ijtimoiy tarmoq ma'lumotlarini chuqur tahlil qilish.
    Sentiment, tarmoq tahlili, muhim postlarni ajratish.
    """

    NEGATIVE_WORDS = ["yomon", "nafrat", "o'ch", "tahdid", "urish", "bad", "hate",
                      "плохо", "ненависть", "угроза"]
    POSITIVE_WORDS = ["yaxshi", "baxt", "sog'", "tinch", "good", "happy",
                      "хорошо", "счастье"]

    def __init__(self):
        pass

    async def analyze_person(
        self,
        posts:   List[SocialPost],
        subject: str,
    ) -> SocialAnalysisResult:
        start = time.time()

        # Sentiment tahlili
        sentiment_score = self._compute_sentiment(posts)
        sentiment       = "negative" if sentiment_score < -0.2 else (
                          "positive" if sentiment_score > 0.2 else "neutral")

        # Mavzular
        key_topics = self._extract_topics(posts)

        # Vaqt chizig'i
        timeline = self._build_timeline(posts)

        # Xavf bahosi
        risk = self._compute_risk(posts, sentiment_score)

        # Muhim postlar (sud uchun dalil bo'lishi mumkin)
        evidence = self._filter_evidence_posts(posts)

        # Aloqalar (soddalashtirilgan)
        connections = []

        return SocialAnalysisResult(
            subject         = subject,
            platforms       = list({p.platform.value for p in posts}),
            total_posts     = len(posts),
            sentiment       = sentiment,
            sentiment_score = round(sentiment_score, 3),
            key_topics      = key_topics,
            timeline        = timeline,
            risk_score      = risk,
            connections     = connections,
            evidence_posts  = evidence,
            duration_ms     = (time.time() - start) * 1000,
        )

    def _compute_sentiment(self, posts: List[SocialPost]) -> float:
        if not posts:
            return 0.0
        total = 0.0
        for post in posts:
            text = post.content.lower()
            neg  = sum(1 for w in self.NEGATIVE_WORDS if w in text)
            pos  = sum(1 for w in self.POSITIVE_WORDS if w in text)
            total += (pos - neg) / max(len(text.split()), 1)
        return max(-1.0, min(1.0, total / len(posts)))

    def _extract_topics(self, posts: List[SocialPost]) -> List[str]:
        hashtags: Dict[str, int] = {}
        for post in posts:
            for tag in post.hashtags:
                hashtags[tag] = hashtags.get(tag, 0) + 1
        return sorted(hashtags, key=hashtags.get, reverse=True)[:5]

    def _build_timeline(self, posts: List[SocialPost]) -> List[dict]:
        sorted_posts = sorted(posts, key=lambda p: p.timestamp)
        timeline = []
        for post in sorted_posts[:20]:
            timeline.append({
                "timestamp": post.timestamp,
                "platform":  post.platform.value,
                "preview":   post.content[:60],
                "engagement": post.likes + post.shares,
            })
        return timeline

    def _compute_risk(self, posts: List[SocialPost], sentiment: float) -> float:
        risk = 0.0
        if sentiment < -0.5:
            risk += 0.4
        threat_words = ["o'ldiraman", "ko'rasan", "qasosim", "kill", "destroy"]
        for post in posts:
            text = post.content.lower()
            hits = sum(1 for w in threat_words if w in text)
            if hits:
                risk += min(0.3 * hits, 0.6)
        return min(1.0, risk)

    def _filter_evidence_posts(self, posts: List[SocialPost]) -> List[SocialPost]:
        evidence = []
        keywords = ["dalil", "iqror", "bo'ldi", "qildim", "evidence", "proof",
                    "признаю", "сделал"]
        for post in posts:
            text = post.content.lower()
            if any(kw in text for kw in keywords):
                evidence.append(post)
        return evidence

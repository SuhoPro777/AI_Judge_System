"""
AI Judge System — Social Media Collector
Ijtimoiy tarmoqlardan ma'lumot yig'ish
"""

import asyncio
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class Platform(Enum):
    FACEBOOK  = "facebook"
    INSTAGRAM = "instagram"
    TELEGRAM  = "telegram"
    TWITTER   = "twitter"
    REDDIT    = "reddit"


@dataclass
class SocialPost:
    id:          str
    platform:    Platform
    author_id:   str
    author_name: str
    content:     str
    timestamp:   float
    url:         Optional[str]  = None
    likes:       int            = 0
    shares:      int            = 0
    comments:    int            = 0
    media_urls:  List[str]      = field(default_factory=list)
    location:    Optional[str]  = None
    hashtags:    List[str]      = field(default_factory=list)
    metadata:    Dict           = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id":          self.id,
            "platform":    self.platform.value,
            "author":      self.author_name,
            "content":     self.content[:200],
            "timestamp":   self.timestamp,
            "engagement":  self.likes + self.shares + self.comments,
        }


@dataclass
class CollectionResult:
    query:       str
    platform:    Platform
    posts:       List[SocialPost]
    collected_at: float   = field(default_factory=time.time)
    total_found: int      = 0

    def to_dict(self) -> dict:
        return {
            "query":       self.query,
            "platform":    self.platform.value,
            "posts":       len(self.posts),
            "total_found": self.total_found,
        }


class SocialMediaCollector:
    """
    Ijtimoiy tarmoqlardan dalillarni yig'ish.
    Har bir platforma uchun API konnektori mavjud.
    """

    def __init__(self, credentials: Dict[str, dict] = None):
        self._creds     = credentials or {}
        self._connectors: Dict[Platform, object] = {}
        self._rate_limits: Dict[Platform, float] = {}

    async def collect(
        self,
        query:    str,
        platform: Platform,
        limit:    int       = 100,
        since:    Optional[float] = None,
    ) -> CollectionResult:
        """
        Platforma'dan postlarni yig'ish.
        """
        # Real tizimda tegishli API chaqiriladi
        # Masalan Telegram: telethon, Twitter: tweepy, Facebook: facebook-sdk

        await self._check_rate_limit(platform)

        # Demo natija
        posts = [
            SocialPost(
                id          = str(uuid.uuid4()),
                platform    = platform,
                author_id   = "user_123",
                author_name = "Foydalanuvchi",
                content     = f"[{platform.value}] Demo post — {query} so'rovi bo'yicha",
                timestamp   = time.time() - 3600,
                hashtags    = ["#demo"],
            )
        ]

        return CollectionResult(
            query       = query,
            platform    = platform,
            posts       = posts,
            total_found = len(posts),
        )

    async def collect_all_platforms(
        self,
        query:    str,
        limit:    int = 50,
    ) -> Dict[str, CollectionResult]:
        tasks = {
            p.value: self.collect(query, p, limit)
            for p in Platform
        }
        results = await asyncio.gather(*tasks.values(), return_exceptions=True)
        return {
            name: res
            for name, res in zip(tasks.keys(), results)
            if isinstance(res, CollectionResult)
        }

    async def get_profile(self, platform: Platform, user_id: str) -> dict:
        """Foydalanuvchi profilini olish"""
        return {
            "user_id":    user_id,
            "platform":   platform.value,
            "found":      False,
            "note":       "API ulanmagan — real tizimda ishlaydi",
        }

    async def _check_rate_limit(self, platform: Platform):
        last = self._rate_limits.get(platform, 0)
        elapsed = time.time() - last
        if elapsed < 1.0:
            await asyncio.sleep(1.0 - elapsed)
        self._rate_limits[platform] = time.time()

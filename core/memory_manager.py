"""
AI Judge System — Memory Manager
Tizim xotirasini boshqarish: qisqa va uzoq muddatli xotira
"""

import asyncio
import json
import time
import uuid
from collections import OrderedDict
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Dict, List, Optional


# ─── Xotira turlari ───────────────────────────────────────────────────────────

class MemoryType(Enum):
    SHORT_TERM  = "short_term"    # Joriy suhbat
    WORKING     = "working"       # Faol ish xotirasi
    LONG_TERM   = "long_term"     # Doimiy xotira
    EPISODIC    = "episodic"      # Voqea xotirasi (ish holatlari)
    SEMANTIC    = "semantic"      # Bilim va faktlar


class MemoryPriority(Enum):
    LOW      = 1
    MEDIUM   = 2
    HIGH     = 3
    CRITICAL = 4


# ─── Ma'lumot modellari ───────────────────────────────────────────────────────

@dataclass
class MemoryEntry:
    """Bitta xotira yozuvi"""
    id: str
    memory_type: MemoryType
    key: str
    value: Any
    priority: MemoryPriority = MemoryPriority.MEDIUM
    created_at: float        = field(default_factory=time.time)
    accessed_at: float       = field(default_factory=time.time)
    access_count: int        = 0
    ttl: Optional[int]       = None     # sekundlarda, None = abadiy
    tags: List[str]          = field(default_factory=list)
    session_id: Optional[str]= None

    def is_expired(self) -> bool:
        if self.ttl is None:
            return False
        return (time.time() - self.created_at) > self.ttl

    def touch(self):
        """Oxirgi kirish vaqtini yangilash"""
        self.accessed_at = time.time()
        self.access_count += 1

    def to_dict(self) -> dict:
        d = asdict(self)
        d["memory_type"] = self.memory_type.value
        d["priority"]    = self.priority.value
        return d


@dataclass
class SessionContext:
    """Bitta sessiya uchun kontekst"""
    session_id: str
    created_at: float    = field(default_factory=time.time)
    last_active: float   = field(default_factory=time.time)
    case_id: Optional[str] = None
    user_id: Optional[str] = None
    metadata: Dict       = field(default_factory=dict)
    history: List[Dict]  = field(default_factory=list)   # Suhbat tarixi

    def add_message(self, role: str, content: str, metadata: dict = None):
        self.history.append({
            "role":      role,
            "content":   content,
            "timestamp": time.time(),
            "metadata":  metadata or {},
        })
        self.last_active = time.time()

    def get_recent_history(self, n: int = 10) -> List[Dict]:
        return self.history[-n:]


# ─── Asosiy Memory Manager ────────────────────────────────────────────────────

class MemoryManager:
    """
    Tizimning xotirasini boshqaradi.
    - Qisqa muddatli: joriy suhbat va ish holati
    - Uzoq muddatli: muhim xulosalar va faktlar
    - Sessiya boshqaruvi
    """

    def __init__(
        self,
        max_short_term: int = 1000,
        max_working:    int = 500,
        short_term_ttl: int = 3600,    # 1 soat
        working_ttl:    int = 7200,    # 2 soat
    ):
        self.max_short_term  = max_short_term
        self.max_working     = max_working
        self.short_term_ttl  = short_term_ttl
        self.working_ttl     = working_ttl

        # Xotira do'konlari
        self._short_term: OrderedDict[str, MemoryEntry]  = OrderedDict()
        self._working:    OrderedDict[str, MemoryEntry]  = OrderedDict()
        self._long_term:  Dict[str, MemoryEntry]         = {}
        self._episodic:   Dict[str, MemoryEntry]         = {}
        self._semantic:   Dict[str, MemoryEntry]         = {}

        # Sessiyalar
        self._sessions: Dict[str, SessionContext] = {}

        # Lock (async xavfsizlik)
        self._lock = asyncio.Lock()

        # Statistika
        self._stats = {
            "total_stored": 0,
            "total_retrieved": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "evictions": 0,
        }

    # ─── Sessiya boshqaruvi ───────────────────────────────────────────────────

    async def create_session(
        self,
        user_id: Optional[str]  = None,
        case_id: Optional[str]  = None,
        metadata: dict          = None,
    ) -> str:
        """Yangi sessiya yaratish"""
        session_id = str(uuid.uuid4())
        async with self._lock:
            self._sessions[session_id] = SessionContext(
                session_id = session_id,
                user_id    = user_id,
                case_id    = case_id,
                metadata   = metadata or {},
            )
        return session_id

    async def get_session(self, session_id: str) -> Optional[SessionContext]:
        return self._sessions.get(session_id)

    async def update_session(self, session_id: str, **kwargs):
        session = self._sessions.get(session_id)
        if session:
            for k, v in kwargs.items():
                if hasattr(session, k):
                    setattr(session, k, v)
            session.last_active = time.time()

    async def add_to_history(
        self,
        session_id: str,
        role: str,
        content: str,
        metadata: dict = None,
    ):
        session = self._sessions.get(session_id)
        if session:
            session.add_message(role, content, metadata)

    async def delete_session(self, session_id: str):
        async with self._lock:
            self._sessions.pop(session_id, None)
            # Sessiyaga tegishli qisqa muddatli xotirani tozalash
            to_delete = [
                k for k, v in self._short_term.items()
                if v.session_id == session_id
            ]
            for k in to_delete:
                del self._short_term[k]

    # ─── Xotira CRUD ──────────────────────────────────────────────────────────

    async def store(
        self,
        key: str,
        value: Any,
        memory_type: MemoryType       = MemoryType.SHORT_TERM,
        priority: MemoryPriority      = MemoryPriority.MEDIUM,
        ttl: Optional[int]            = None,
        tags: List[str]               = None,
        session_id: Optional[str]     = None,
    ) -> str:
        """Xotiraga ma'lumot saqlash"""
        entry = MemoryEntry(
            id          = str(uuid.uuid4()),
            memory_type = memory_type,
            key         = key,
            value       = value,
            priority    = priority,
            ttl         = ttl or self._default_ttl(memory_type),
            tags        = tags or [],
            session_id  = session_id,
        )

        async with self._lock:
            store = self._get_store(memory_type)
            store[key]  = entry
            self._stats["total_stored"] += 1

            # Hajm nazorati
            await self._evict_if_needed(memory_type)

        return entry.id

    async def retrieve(
        self,
        key: str,
        memory_type: Optional[MemoryType] = None,
    ) -> Optional[Any]:
        """Xotiradan ma'lumot olish"""
        stores = (
            [self._get_store(memory_type)]
            if memory_type
            else [self._short_term, self._working, self._long_term,
                  self._episodic, self._semantic]
        )

        for store in stores:
            if key in store:
                entry = store[key]
                if entry.is_expired():
                    del store[key]
                    continue
                entry.touch()
                self._stats["total_retrieved"] += 1
                self._stats["cache_hits"] += 1
                return entry.value

        self._stats["cache_misses"] += 1
        return None

    async def delete(self, key: str, memory_type: Optional[MemoryType] = None):
        """Xotiradan o'chirish"""
        async with self._lock:
            if memory_type:
                self._get_store(memory_type).pop(key, None)
            else:
                for store in [self._short_term, self._working,
                               self._long_term, self._episodic, self._semantic]:
                    store.pop(key, None)

    async def search_by_tags(
        self,
        tags: List[str],
        memory_type: Optional[MemoryType] = None,
    ) -> List[MemoryEntry]:
        """Teglar bo'yicha qidirish"""
        tag_set = set(tags)
        results = []

        stores = (
            [self._get_store(memory_type)]
            if memory_type
            else [self._short_term, self._working, self._long_term,
                  self._episodic, self._semantic]
        )

        for store in stores:
            for entry in store.values():
                if not entry.is_expired() and tag_set.intersection(entry.tags):
                    results.append(entry)

        return sorted(results, key=lambda e: e.priority.value, reverse=True)

    async def clear_expired(self):
        """Muddati o'tgan yozuvlarni tozalash"""
        async with self._lock:
            for store in [self._short_term, self._working, self._long_term,
                          self._episodic, self._semantic]:
                expired = [k for k, v in store.items() if v.is_expired()]
                for k in expired:
                    del store[k]

    # ─── Ishchi xotira (working memory) ──────────────────────────────────────

    async def push_context(self, session_id: str, context: dict):
        """Faol kontekstni saqlash"""
        key = f"ctx:{session_id}"
        await self.store(
            key         = key,
            value       = context,
            memory_type = MemoryType.WORKING,
            priority    = MemoryPriority.HIGH,
            session_id  = session_id,
        )

    async def get_context(self, session_id: str) -> Optional[dict]:
        """Faol kontekstni olish"""
        return await self.retrieve(f"ctx:{session_id}", MemoryType.WORKING)

    # ─── Uzoq muddatli xotira ─────────────────────────────────────────────────

    async def remember(self, key: str, value: Any, tags: List[str] = None):
        """Muhim ma'lumotni doimiy saqlash"""
        await self.store(
            key         = key,
            value       = value,
            memory_type = MemoryType.LONG_TERM,
            priority    = MemoryPriority.HIGH,
            ttl         = None,   # Abadiy
            tags        = tags,
        )

    async def recall(self, key: str) -> Optional[Any]:
        """Uzoq muddatli xotiradan olish"""
        return await self.retrieve(key, MemoryType.LONG_TERM)

    # ─── Statistika ──────────────────────────────────────────────────────────

    def get_stats(self) -> dict:
        hit_rate = 0.0
        total = self._stats["cache_hits"] + self._stats["cache_misses"]
        if total > 0:
            hit_rate = self._stats["cache_hits"] / total * 100

        return {
            **self._stats,
            "hit_rate_percent": round(hit_rate, 2),
            "short_term_count": len(self._short_term),
            "working_count":    len(self._working),
            "long_term_count":  len(self._long_term),
            "episodic_count":   len(self._episodic),
            "semantic_count":   len(self._semantic),
            "active_sessions":  len(self._sessions),
        }

    # ─── Yordamchi metodlar ───────────────────────────────────────────────────

    def _get_store(self, memory_type: MemoryType) -> dict:
        return {
            MemoryType.SHORT_TERM: self._short_term,
            MemoryType.WORKING:    self._working,
            MemoryType.LONG_TERM:  self._long_term,
            MemoryType.EPISODIC:   self._episodic,
            MemoryType.SEMANTIC:   self._semantic,
        }[memory_type]

    def _default_ttl(self, memory_type: MemoryType) -> Optional[int]:
        return {
            MemoryType.SHORT_TERM: self.short_term_ttl,
            MemoryType.WORKING:    self.working_ttl,
            MemoryType.LONG_TERM:  None,
            MemoryType.EPISODIC:   86400 * 7,   # 1 hafta
            MemoryType.SEMANTIC:   None,
        }.get(memory_type)

    async def _evict_if_needed(self, memory_type: MemoryType):
        """Hajm oshib ketsa, eng kam ishlatilganini o'chirish (LRU)"""
        limits = {
            MemoryType.SHORT_TERM: self.max_short_term,
            MemoryType.WORKING:    self.max_working,
        }
        limit = limits.get(memory_type)
        if limit is None:
            return

        store = self._get_store(memory_type)
        while len(store) > limit:
            # LRU: eng eski, eng past prioritet
            evict_key = min(
                store.keys(),
                key=lambda k: (store[k].priority.value, store[k].accessed_at)
            )
            del store[evict_key]
            self._stats["evictions"] += 1

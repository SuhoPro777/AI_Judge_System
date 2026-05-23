"""
AI Judge System — Conversation Manager
Ko'p sessiyali suhbatlarni boshqarish
"""

import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Conversation:
    id:         str   = field(default_factory=lambda: str(uuid.uuid4()))
    user_id:    str   = ""
    case_id:    Optional[str] = None
    title:      str   = "Yangi suhbat"
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    message_count: int = 0
    active:     bool  = True
    metadata:   Dict  = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id":            self.id,
            "user_id":       self.user_id,
            "case_id":       self.case_id,
            "title":         self.title,
            "created_at":    self.created_at,
            "message_count": self.message_count,
            "active":        self.active,
        }


class ConversationManager:
    """
    Barcha foydalanuvchi suhbatlarini boshqaradi.
    Sessiyalar, tarix va kontekstni saqlaydi.
    """

    def __init__(self, max_per_user: int = 100):
        self.max_per_user   = max_per_user
        self._conversations: Dict[str, Conversation] = {}
        self._user_index:    Dict[str, List[str]]     = {}

    def create(self, user_id: str, case_id: str = None, title: str = None) -> Conversation:
        conv = Conversation(
            user_id = user_id,
            case_id = case_id,
            title   = title or f"Suhbat {time.strftime('%d.%m %H:%M')}",
        )
        self._conversations[conv.id] = conv
        self._user_index.setdefault(user_id, []).append(conv.id)
        self._enforce_limit(user_id)
        return conv

    def get(self, conv_id: str) -> Optional[Conversation]:
        return self._conversations.get(conv_id)

    def list_user(self, user_id: str, active_only: bool = True) -> List[Conversation]:
        ids  = self._user_index.get(user_id, [])
        convs = [self._conversations[i] for i in ids if i in self._conversations]
        if active_only:
            convs = [c for c in convs if c.active]
        return sorted(convs, key=lambda c: c.updated_at, reverse=True)

    def touch(self, conv_id: str):
        conv = self._conversations.get(conv_id)
        if conv:
            conv.updated_at    = time.time()
            conv.message_count += 1

    def archive(self, conv_id: str):
        conv = self._conversations.get(conv_id)
        if conv:
            conv.active = False

    def delete(self, conv_id: str):
        conv = self._conversations.pop(conv_id, None)
        if conv:
            ids = self._user_index.get(conv.user_id, [])
            if conv_id in ids:
                ids.remove(conv_id)

    def _enforce_limit(self, user_id: str):
        ids = self._user_index.get(user_id, [])
        while len(ids) > self.max_per_user:
            oldest = ids.pop(0)
            self._conversations.pop(oldest, None)

    def stats(self) -> dict:
        return {
            "total_conversations": len(self._conversations),
            "total_users":         len(self._user_index),
            "active":              sum(1 for c in self._conversations.values() if c.active),
        }

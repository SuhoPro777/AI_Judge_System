"""
AI Judge System — Chat Handler
Foydalanuvchi xabarlari va javoblarni boshqarish
"""

import asyncio
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, AsyncIterator, Callable, Dict, List, Optional


class MessageRole(Enum):
    USER      = "user"
    ASSISTANT = "assistant"
    SYSTEM    = "system"

class MessageType(Enum):
    TEXT     = "text"
    EVIDENCE = "evidence"
    VERDICT  = "verdict"
    ALERT    = "alert"
    COMMAND  = "command"


@dataclass
class Message:
    id:         str          = field(default_factory=lambda: str(uuid.uuid4()))
    role:       MessageRole  = MessageRole.USER
    msg_type:   MessageType  = MessageType.TEXT
    content:    str          = ""
    metadata:   Dict         = field(default_factory=dict)
    timestamp:  float        = field(default_factory=time.time)
    session_id: Optional[str]= None

    def to_dict(self) -> dict:
        return {
            "id":         self.id,
            "role":       self.role.value,
            "type":       self.msg_type.value,
            "content":    self.content,
            "timestamp":  self.timestamp,
            "session_id": self.session_id,
        }


class ChatHandler:
    """
    Chat xabarlarini qabul qilib, CoreEngine ga yo'naltiradi.
    Stream va oddiy javob rejimlarini qo'llab-quvvatlaydi.
    """

    COMMANDS = {
        "/yangi":   "create_case",
        "/tahlil":  "analyze_case",
        "/yordam":  "help",
        "/holat":   "status",
        "/tozala":  "clear",
    }

    def __init__(self, engine=None):
        self._engine  = engine
        self._history: Dict[str, List[Message]] = {}
        self._hooks:   List[Callable]            = []

    def add_hook(self, hook: Callable):
        """Har bir xabar uchun hook (logging, analytics uchun)"""
        self._hooks.append(hook)

    async def handle(
        self,
        content:    str,
        session_id: str        = None,
        case_id:    str        = None,
        msg_type:   MessageType= MessageType.TEXT,
    ) -> Message:
        if not session_id:
            session_id = str(uuid.uuid4())

        user_msg = Message(
            role       = MessageRole.USER,
            msg_type   = msg_type,
            content    = content,
            session_id = session_id,
        )
        self._save_message(session_id, user_msg)
        await self._run_hooks(user_msg)

        # Komandalar
        if content.strip().startswith("/"):
            reply_content = await self._handle_command(content.strip(), session_id, case_id)
        else:
            reply_content = await self._process_message(content, session_id, case_id)

        reply = Message(
            role       = MessageRole.ASSISTANT,
            content    = reply_content,
            session_id = session_id,
        )
        self._save_message(session_id, reply)
        await self._run_hooks(reply)
        return reply

    async def _handle_command(self, cmd: str, session_id: str, case_id: str) -> str:
        parts  = cmd.split()
        action = self.COMMANDS.get(parts[0])

        if action == "help":
            return (
                "📋 **Mavjud komandalar:**\n"
                "/yangi — yangi ish yaratish\n"
                "/tahlil [case_id] — ishni tahlil qilish\n"
                "/holat — tizim holati\n"
                "/tozala — suhbatni tozalash\n"
                "/yordam — ushbu yordam"
            )
        if action == "status":
            if self._engine:
                h = await self._engine.health_check()
                return f"✅ Tizim: {h['status']} | Ishlar: {h['cases_total']}"
            return "Tizim ulanmagan"
        if action == "clear":
            self._history[session_id] = []
            return "🗑️ Suhbat tozalandi"
        return f"Noma'lum komanda: {parts[0]}. /yordam yozing"

    async def _process_message(self, content: str, session_id: str, case_id: str) -> str:
        if self._engine:
            resp = await self._engine.chat(content, session_id=session_id, case_id=case_id)
            if resp.success:
                return resp.data.get("answer", "Javob topilmadi")
            return f"Xato: {resp.error}"
        return f"Echo: {content}"

    def _save_message(self, session_id: str, msg: Message):
        if session_id not in self._history:
            self._history[session_id] = []
        self._history[session_id].append(msg)

    async def _run_hooks(self, msg: Message):
        for hook in self._hooks:
            try:
                if asyncio.iscoroutinefunction(hook):
                    await hook(msg)
                else:
                    hook(msg)
            except Exception:
                pass

    def get_history(self, session_id: str, limit: int = 50) -> List[Dict]:
        msgs = self._history.get(session_id, [])
        return [m.to_dict() for m in msgs[-limit:]]

    def clear_session(self, session_id: str):
        self._history.pop(session_id, None)

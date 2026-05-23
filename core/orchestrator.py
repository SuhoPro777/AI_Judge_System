"""
AI Judge System — Orchestrator
Barcha tashqi modullar bilan CoreEngine ni bog'laydi
"""

import asyncio
import logging
from typing import Any, Callable, Dict, List, Optional, Type

from .engine import CoreEngine, EngineResponse
from .config import AppConfig, config

logger = logging.getLogger(__name__)


# ─── Modul interfeysi ─────────────────────────────────────────────────────────

class BaseModule:
    """Barcha modullar uchun asosiy klass"""

    name: str = "base"

    def __init__(self, engine: "Orchestrator"):
        self.engine = engine
        self.logger = logging.getLogger(f"module.{self.name}")

    async def initialize(self) -> bool:
        return True

    async def shutdown(self):
        pass

    def get_handlers(self) -> Dict[str, Callable]:
        """Planning engine uchun handlerlar"""
        return {}


# ─── Orchestrator ─────────────────────────────────────────────────────────────

class Orchestrator:
    """
    Barcha modullarni boshqaruvchi markaziy koordinator.

    Tashqi modullarni (law, evidence, vision, audio...) CoreEngine ga ulaydi.
    Modullar dinamik tarzda qo'shiladi va o'chiriladi.

    Ishlatish:
        orc = Orchestrator()
        orc.register_module(LawModule)
        orc.register_module(EvidenceModule)
        await orc.start()
    """

    def __init__(self, app_config: AppConfig = None):
        self.config = app_config or config
        self.core   = CoreEngine(app_config)

        # Ro'yxatdan o'tgan modullar
        self._modules: Dict[str, BaseModule] = {}
        self._module_classes: Dict[str, Type[BaseModule]] = {}

        # Event tizimi
        self._event_handlers: Dict[str, List[Callable]] = {}

        # Holat
        self._running = False

    # ─── Modul boshqaruvi ─────────────────────────────────────────────────────

    def register_module(self, module_class: Type[BaseModule]):
        """Modul sinfini ro'yxatdan o'tkazish"""
        name = module_class.name
        self._module_classes[name] = module_class
        logger.info(f"Modul ro'yxatdan o'tdi: {name}")

    async def load_module(self, name: str) -> bool:
        """Modulni yuklash va ishga tushirish"""
        if name not in self._module_classes:
            logger.error(f"Modul topilmadi: {name}")
            return False

        if name in self._modules:
            logger.warning(f"Modul allaqachon yuklangan: {name}")
            return True

        try:
            module = self._module_classes[name](self)
            ok     = await module.initialize()

            if ok:
                self._modules[name] = module
                # Handlerlarni planning engine ga ro'yxatdan o'tkazish
                handlers = module.get_handlers()
                if handlers:
                    self.core.planning.register_module(name, handlers)
                logger.info(f"✓ Modul yuklandi: {name}")
                await self.emit("module.loaded", {"name": name})
            return ok

        except Exception as e:
            logger.error(f"Modul yuklash xatosi [{name}]: {e}")
            return False

    async def unload_module(self, name: str):
        """Modulni o'chirish"""
        if name in self._modules:
            await self._modules[name].shutdown()
            del self._modules[name]
            logger.info(f"Modul o'chirildi: {name}")
            await self.emit("module.unloaded", {"name": name})

    def get_module(self, name: str) -> Optional[BaseModule]:
        return self._modules.get(name)

    def list_modules(self) -> List[str]:
        return list(self._modules.keys())

    # ─── Event tizimi ─────────────────────────────────────────────────────────

    def on(self, event: str, handler: Callable):
        """Event tinglovchisi qo'shish"""
        if event not in self._event_handlers:
            self._event_handlers[event] = []
        self._event_handlers[event].append(handler)

    async def emit(self, event: str, data: dict = None):
        """Event yuborish"""
        handlers = self._event_handlers.get(event, [])
        for handler in handlers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(data or {})
                else:
                    handler(data or {})
            except Exception as e:
                logger.warning(f"Event handler xatosi [{event}]: {e}")

    # ─── Tizim boshqaruvi ─────────────────────────────────────────────────────

    async def start(self, load_all_modules: bool = True) -> bool:
        """Orchestrator va barcha modullarni ishga tushirish"""
        logger.info("Orchestrator ishga tushirilmoqda...")

        ok = await self.core.initialize()
        if not ok:
            return False

        if load_all_modules:
            for name in list(self._module_classes.keys()):
                await self.load_module(name)

        self._running = True
        await self.emit("system.started", {"modules": self.list_modules()})
        logger.info(f"✓ Orchestrator tayyor | Modullar: {self.list_modules()}")
        return True

    async def stop(self):
        """Barcha modullar va tizimni to'xtatish"""
        logger.info("Orchestrator to'xtatilmoqda...")
        self._running = False

        # Modullarni teskari tartibda to'xtatish
        for name in reversed(list(self._modules.keys())):
            await self._modules[name].shutdown()
        self._modules.clear()

        await self.core.shutdown()
        await self.emit("system.stopped", {})
        logger.info("✓ Orchestrator to'xtatildi")

    # ─── CoreEngine methodlarini proxy qilish ────────────────────────────────

    async def create_case(self, **kwargs) -> EngineResponse:
        return await self.core.create_case(**kwargs)

    async def add_evidence(self, case_id: str, evidence: dict) -> EngineResponse:
        return await self.core.add_evidence(case_id, evidence)

    async def analyze_case(self, case_id: str, **kwargs) -> EngineResponse:
        return await self.core.analyze_case(case_id, **kwargs)

    async def chat(self, message: str, **kwargs) -> EngineResponse:
        return await self.core.chat(message, **kwargs)

    async def health_check(self) -> dict:
        base = await self.core.health_check()
        return {
            **base,
            "modules":    self.list_modules(),
            "orchestrator_running": self._running,
        }

    # ─── Context manager ──────────────────────────────────────────────────────

    async def __aenter__(self):
        await self.start()
        return self

    async def __aexit__(self, *args):
        await self.stop()


# ─── Singleton ───────────────────────────────────────────────────────────────

_orchestrator: Optional[Orchestrator] = None


def get_orchestrator() -> Orchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = Orchestrator()
    return _orchestrator


async def init_orchestrator(app_config: AppConfig = None) -> Orchestrator:
    global _orchestrator
    _orchestrator = Orchestrator(app_config)
    await _orchestrator.start()
    return _orchestrator

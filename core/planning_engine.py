"""
AI Judge System — Planning Engine
Murakkab vazifalarni rejalashtirish va bajarish tartibi
"""

import asyncio
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional


# ─── Turlari ──────────────────────────────────────────────────────────────────

class TaskStatus(Enum):
    PENDING    = "pending"
    RUNNING    = "running"
    COMPLETED  = "completed"
    FAILED     = "failed"
    SKIPPED    = "skipped"
    CANCELLED  = "cancelled"


class TaskPriority(Enum):
    LOW      = 1
    NORMAL   = 2
    HIGH     = 3
    URGENT   = 4
    CRITICAL = 5


class PlanStatus(Enum):
    DRAFT      = "draft"
    ACTIVE     = "active"
    PAUSED     = "paused"
    COMPLETED  = "completed"
    FAILED     = "failed"
    CANCELLED  = "cancelled"


# ─── Ma'lumot modellari ───────────────────────────────────────────────────────

@dataclass
class Task:
    """Bitta bajarilishi kerak bo'lgan vazifa"""
    id: str
    name: str
    description: str                   = ""
    module: str                        = ""           # Qaysi modul bajaradi
    action: str                        = ""           # Qaysi funksiya
    params: Dict                       = field(default_factory=dict)
    dependencies: List[str]            = field(default_factory=list)  # Task ID lar
    priority: TaskPriority             = TaskPriority.NORMAL
    status: TaskStatus                 = TaskStatus.PENDING
    result: Optional[Any]             = None
    error: Optional[str]              = None
    timeout: int                       = 60           # soniya
    retry_count: int                   = 0
    max_retries: int                   = 2
    created_at: float                  = field(default_factory=time.time)
    started_at: Optional[float]       = None
    completed_at: Optional[float]     = None

    @property
    def duration_ms(self) -> Optional[float]:
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at) * 1000
        return None

    @property
    def is_done(self) -> bool:
        return self.status in (
            TaskStatus.COMPLETED,
            TaskStatus.FAILED,
            TaskStatus.SKIPPED,
            TaskStatus.CANCELLED,
        )

    def can_retry(self) -> bool:
        return self.status == TaskStatus.FAILED and self.retry_count < self.max_retries


@dataclass
class Plan:
    """To'liq bajarish rejasi"""
    id: str                             = field(default_factory=lambda: str(uuid.uuid4()))
    goal: str                          = ""
    tasks: List[Task]                  = field(default_factory=list)
    status: PlanStatus                 = PlanStatus.DRAFT
    created_at: float                  = field(default_factory=time.time)
    started_at: Optional[float]       = None
    completed_at: Optional[float]     = None
    context: Dict                      = field(default_factory=dict)
    metadata: Dict                     = field(default_factory=dict)

    @property
    def progress(self) -> float:
        if not self.tasks:
            return 0.0
        done = sum(1 for t in self.tasks if t.is_done)
        return done / len(self.tasks)

    @property
    def duration_ms(self) -> Optional[float]:
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at) * 1000
        return None

    def get_task(self, task_id: str) -> Optional[Task]:
        return next((t for t in self.tasks if t.id == task_id), None)

    def get_pending_tasks(self) -> List[Task]:
        return [t for t in self.tasks if t.status == TaskStatus.PENDING]

    def get_ready_tasks(self) -> List[Task]:
        """Barcha bog'liqliklari bajarilgan vazifalar"""
        completed_ids = {
            t.id for t in self.tasks if t.status == TaskStatus.COMPLETED
        }
        return [
            t for t in self.tasks
            if t.status == TaskStatus.PENDING
            and all(dep in completed_ids for dep in t.dependencies)
        ]

    def summary(self) -> dict:
        status_counts = {}
        for t in self.tasks:
            k = t.status.value
            status_counts[k] = status_counts.get(k, 0) + 1
        return {
            "id":          self.id,
            "goal":        self.goal,
            "status":      self.status.value,
            "progress":    round(self.progress * 100, 1),
            "tasks_total": len(self.tasks),
            "task_status": status_counts,
            "duration_ms": self.duration_ms,
        }


# ─── Planning Engine ──────────────────────────────────────────────────────────

class PlanningEngine:
    """
    Murakkab vazifalarni rejalashtirish va bajarish.

    Xususiyatlari:
    - Parallel va ketma-ket bajarish
    - Bog'liqliklarni avtomatik aniqlash
    - Xato boshqaruvi va qayta urinish
    - Dinamik rejalashtirish (bajarish jarayonida o'zgartirish)
    """

    def __init__(self, max_parallel: int = 4):
        self.max_parallel   = max_parallel
        self._plans: Dict[str, Plan]             = {}
        self._handlers: Dict[str, Callable]      = {}   # module.action → funksiya
        self._lock           = asyncio.Lock()
        self._semaphore      = asyncio.Semaphore(max_parallel)

    # ─── Handler ro'yxatdan o'tkazish ────────────────────────────────────────

    def register(self, module: str, action: str, handler: Callable):
        """Vazifa bajaruvchisini ro'yxatdan o'tkazish"""
        key = f"{module}.{action}"
        self._handlers[key] = handler

    def register_module(self, module: str, handlers: Dict[str, Callable]):
        """Butun modulni ro'yxatdan o'tkazish"""
        for action, handler in handlers.items():
            self.register(module, action, handler)

    # ─── Reja yaratish ────────────────────────────────────────────────────────

    def create_plan(self, goal: str, context: dict = None) -> Plan:
        """Bo'sh reja yaratish"""
        plan = Plan(goal=goal, context=context or {})
        self._plans[plan.id] = plan
        return plan

    def add_task(
        self,
        plan: Plan,
        name: str,
        module: str,
        action: str,
        params: dict          = None,
        dependencies: list    = None,
        priority: TaskPriority= TaskPriority.NORMAL,
        timeout: int          = 60,
        description: str      = "",
    ) -> Task:
        """Rejaga vazifa qo'shish"""
        task = Task(
            id           = str(uuid.uuid4()),
            name         = name,
            description  = description,
            module       = module,
            action       = action,
            params       = params or {},
            dependencies = dependencies or [],
            priority     = priority,
            timeout      = timeout,
        )
        plan.tasks.append(task)
        return task

    # ─── Reja bajarish ────────────────────────────────────────────────────────

    async def execute(
        self,
        plan: Plan,
        on_task_start: Callable    = None,
        on_task_complete: Callable = None,
        on_task_error: Callable    = None,
    ) -> Plan:
        """
        Rejani to'liq bajarish.
        Parallel bajarishni qo'llab-quvvatlaydi.
        """
        plan.status     = PlanStatus.ACTIVE
        plan.started_at = time.time()

        try:
            await self._execute_dag(plan, on_task_start, on_task_complete, on_task_error)

            failed = [t for t in plan.tasks if t.status == TaskStatus.FAILED]
            plan.status = PlanStatus.FAILED if failed else PlanStatus.COMPLETED

        except asyncio.CancelledError:
            plan.status = PlanStatus.CANCELLED
            raise
        except Exception as e:
            plan.status = PlanStatus.FAILED
            raise
        finally:
            plan.completed_at = time.time()

        return plan

    async def _execute_dag(
        self,
        plan: Plan,
        on_start:    Callable = None,
        on_complete: Callable = None,
        on_error:    Callable = None,
    ):
        """DAG (bog'liqliklar grafigi) bo'yicha bajarish"""
        max_iterations = len(plan.tasks) * 2
        iteration      = 0

        while True:
            iteration += 1
            if iteration > max_iterations:
                break

            ready = plan.get_ready_tasks()
            if not ready:
                # Tugadi yoki deadlock
                pending = plan.get_pending_tasks()
                if pending:
                    # Deadlock — bog'liqlik xatosi
                    for t in pending:
                        t.status = TaskStatus.FAILED
                        t.error  = "Bog'liqlik deadlock'i aniqlandi"
                break

            # Parallel bajarish
            batch = sorted(ready, key=lambda t: -t.priority.value)
            await asyncio.gather(*[
                self._run_task(plan, task, on_start, on_complete, on_error)
                for task in batch
            ])

    async def _run_task(
        self,
        plan: Plan,
        task: Task,
        on_start:    Callable = None,
        on_complete: Callable = None,
        on_error:    Callable = None,
    ):
        """Bitta vazifani bajarish"""
        async with self._semaphore:
            task.status     = TaskStatus.RUNNING
            task.started_at = time.time()

            if on_start:
                await self._safe_callback(on_start, plan, task)

            try:
                result = await self._dispatch(task, plan.context)
                task.result       = result
                task.status       = TaskStatus.COMPLETED
                task.completed_at = time.time()

                if on_complete:
                    await self._safe_callback(on_complete, plan, task)

            except asyncio.TimeoutError:
                task.status = TaskStatus.FAILED
                task.error  = f"Timeout ({task.timeout}s)"
                await self._handle_retry(plan, task, on_start, on_complete, on_error)

            except Exception as e:
                task.status       = TaskStatus.FAILED
                task.error        = str(e)
                task.completed_at = time.time()

                if on_error:
                    await self._safe_callback(on_error, plan, task, e)

                await self._handle_retry(plan, task, on_start, on_complete, on_error)

    async def _dispatch(self, task: Task, context: dict) -> Any:
        """Vazifa uchun handler topib bajarish"""
        key = f"{task.module}.{task.action}"
        handler = self._handlers.get(key)

        if not handler:
            raise ValueError(f"Handler topilmadi: {key}")

        # Kontekstni params ga qo'shish
        params = {**task.params, "_context": context, "_task_id": task.id}

        return await asyncio.wait_for(
            handler(**params) if asyncio.iscoroutinefunction(handler)
            else asyncio.get_event_loop().run_in_executor(None, lambda: handler(**params)),
            timeout=task.timeout,
        )

    async def _handle_retry(
        self,
        plan: Plan,
        task: Task,
        on_start:    Callable,
        on_complete: Callable,
        on_error:    Callable,
    ):
        """Muvaffaqiyatsiz vazifani qayta urinish"""
        if task.can_retry():
            task.retry_count += 1
            task.status       = TaskStatus.PENDING
            task.error        = None
            await asyncio.sleep(2 ** task.retry_count)   # Eksponensial kechikish
            await self._run_task(plan, task, on_start, on_complete, on_error)

    async def _safe_callback(self, callback: Callable, *args):
        try:
            if asyncio.iscoroutinefunction(callback):
                await callback(*args)
            else:
                callback(*args)
        except Exception:
            pass   # Callback xatosi butun jarayonni to'xtatmasin

    # ─── Qulay reja shablonlari ────────────────────────────────────────────────

    def case_analysis_plan(self, case_data: dict) -> Plan:
        """Ish (case) tahlili uchun standart reja"""
        plan = self.create_plan(
            goal    = f"Ish tahlili: {case_data.get('title', 'Nomalum')}",
            context = case_data,
        )

        # 1. Dalillarni yig'ish
        t_collect = self.add_task(
            plan, "Dalillarni yig'ish", "evidence", "collect",
            params={"case_id": case_data.get("id")},
            priority=TaskPriority.HIGH,
        )

        # 2. Huquqiy tahlil (dalillar tayyorgandan keyin)
        t_law = self.add_task(
            plan, "Huquqiy tahlil", "law", "analyze",
            params={"case_id": case_data.get("id")},
            dependencies=[t_collect.id],
            priority=TaskPriority.HIGH,
        )

        # 3. Media tahlil (parallel)
        t_media = self.add_task(
            plan, "Media dalillar tahlili", "vision", "analyze_media",
            params={"case_id": case_data.get("id")},
            dependencies=[t_collect.id],
            priority=TaskPriority.NORMAL,
        )

        # 4. Yakuniy xulosa (hammasi tayyor bo'lgandan keyin)
        self.add_task(
            plan, "Yakuniy xulosa", "core", "conclude",
            params={"case_id": case_data.get("id")},
            dependencies=[t_law.id, t_media.id],
            priority=TaskPriority.CRITICAL,
        )

        return plan

    # ─── Monitoring ───────────────────────────────────────────────────────────

    def get_plan(self, plan_id: str) -> Optional[Plan]:
        return self._plans.get(plan_id)

    def list_plans(self, status: PlanStatus = None) -> List[Plan]:
        plans = list(self._plans.values())
        if status:
            plans = [p for p in plans if p.status == status]
        return sorted(plans, key=lambda p: p.created_at, reverse=True)

    async def cancel_plan(self, plan_id: str):
        plan = self._plans.get(plan_id)
        if plan and plan.status == PlanStatus.ACTIVE:
            plan.status = PlanStatus.CANCELLED
            for task in plan.tasks:
                if task.status in (TaskStatus.PENDING, TaskStatus.RUNNING):
                    task.status = TaskStatus.CANCELLED

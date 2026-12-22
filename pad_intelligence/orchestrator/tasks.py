"""Retained authoring with opt-in protected checkpoints and explicit reconciliation."""
import asyncio
import json
from collections import OrderedDict
from dataclasses import dataclass, field
from hashlib import sha256
from time import perf_counter
from uuid import uuid4
from pad_mcp.models import PadError


@dataclass
class AuthoringTask:
    task_id: str
    spec: object
    session: str
    hwnd: int | None
    fingerprint: str
    requested_hwnd: int | None = None
    status: str = "ready"
    verified_actions: int = 0
    result: dict = field(default_factory=dict)
    elapsed_seconds: float = 0
    revision: int = 1
    durable: bool = False
    generation: int = 0
    requires_reconciliation: bool = False
    evidence: dict = field(default_factory=dict)
    pending_mutation: dict | None = None
    recovery_attempts: int = 0
    recovery_failure: str | None = None


def plan_fingerprint(spec):
    return sha256(json.dumps(spec.model_dump(mode="json"), sort_keys=True,
                            separators=(",", ":")).encode()).hexdigest()


class AuthoringTasks:
    def __init__(self, capacity=64, store=None):
        self.capacity = capacity
        self.records = OrderedDict()
        self.lock = asyncio.Lock()
        self.store = store

    def persist(self, task):
        if not task.durable:
            return
        if self.store is None:
            raise PadError("TASK_STORAGE_UNAVAILABLE", "Protected task storage is unavailable.")
        payload = {key: value for key, value in vars(task).items() if key != "generation"}
        payload["spec"] = task.spec.model_dump(mode="json")
        # Native results can contain sensitive UI values. Keep only verification
        # flags/errors here; independently captured evidence is encrypted too.
        payload["result"] = {"error": task.result.get("error"), "data": self.view(task.task_id)["verification"]}
        task.generation = self.store.write(payload, task.generation)

    def load(self, task_id):
        if task_id in self.records:
            return self.records[task_id]
        if self.store is None:
            raise PadError("TASK_NOT_FOUND", "Task is unknown or no longer retained.")
        from pad_mcp.authoring import FlowSpec
        document = self.store.read(task_id)
        try:
            values = document["task"].copy()
            from .mixed import MixedDraft
            model = MixedDraft if "steps" in values["spec"] else FlowSpec
            values["spec"] = model.model_validate(values["spec"])
            task = AuthoringTask(**values, generation=document["generation"])
            if (task.fingerprint != plan_fingerprint(task.spec) or not task.durable
                    or type(task.verified_actions) is not int
                    or not 0 <= task.verified_actions <= len(task.spec.actions)
                    or task.status not in {"ready", "building", "paused", "completed", "recovery_required"}):
                raise ValueError()
        except (ValueError, TypeError, KeyError) as exc:
            raise PadError("TASK_CHECKPOINT_UNREADABLE", "Task checkpoint schema or plan fingerprint is invalid.") from exc
        if len(self.records) >= self.capacity:
            expired = next((key for key, old in self.records.items() if old.status == "completed"), None)
            if expired is None:
                raise PadError("TASK_CAPACITY", "Retained task capacity reached.")
            del self.records[expired]
        task.requires_reconciliation = task.status != "completed"
        if task.requires_reconciliation:
            task.status = "recovery_required"
        self.records[task_id] = task
        return task

    def list_tasks(self):
        try:
            ids = set(self.records) | (set(self.store.ids()) if self.store else set())
            return {"ok": True, "tasks": [self.view(key) for key in sorted(ids)]}
        except PadError as exc:
            return self.error(exc.code, exc.message)

    def create(self, spec, session, hwnd=None, durable=False, evidence=None, count=0):
        if durable or self.store is not None:
            if self.store is None:
                return self.error("TASK_STORAGE_UNAVAILABLE", "Protected task storage is unavailable.")
            try:
                for task_id in self.store.ids():
                    self.load(task_id)
            except PadError as exc:
                return self.error(exc.code, exc.message)
        fingerprint = plan_fingerprint(spec)
        for task in self.records.values():
            if (task.fingerprint, task.requested_hwnd) == (fingerprint, hwnd):
                if durable and not task.durable:
                    if task.status != "ready":
                        return self.error("TASK_ALREADY_STARTED", "Durability must be selected before authoring.", task.task_id)
                    task.durable = True
                    try:
                        self.persist(task)
                    except PadError as exc:
                        task.durable = False
                        return self.error(exc.code, exc.message, task.task_id)
                return self.view(task.task_id)
            if task.status not in {"completed", "cancelled"} and (
                (hwnd is not None and task.hwnd == hwnd) or task.spec.name.casefold() == spec.name.casefold()
            ):
                return self.error("TARGET_RESERVED", "Continue the existing task for this target.", task.task_id)
        if len(self.records) >= self.capacity:
            expired = next((key for key, task in self.records.items()
                            if task.status in {"completed", "cancelled"}), None)
            if expired is None:
                return self.error("TASK_CAPACITY", "Retained tasks require completion before accepting more work.")
            del self.records[expired]
        task = AuthoringTask(uuid4().hex, spec.model_copy(deep=True), session, hwnd, fingerprint,
                             requested_hwnd=hwnd, durable=durable, evidence=evidence or {}, verified_actions=count)
        self.records[task.task_id] = task
        try:
            self.persist(task)
        except PadError as exc:
            self.records.pop(task.task_id)
            return self.error(exc.code, exc.message)
        return self.view(task.task_id)

    @staticmethod
    def error(code, message, task_id=None):
        return {"ok": False, "task_id": task_id, "error": {"code": code, "message": message},
                "executed": False}

    def view(self, task_id):
        try:
            task = self.load(task_id)
        except PadError as exc:
            return self.error(exc.code, exc.message, task_id)
        return {"ok": task.status != "recovery_required", "task_id": task_id, "revision": task.revision,
                "status": task.status, "hwnd": task.hwnd,
                "progress": {"verified_actions": task.verified_actions, "total_actions": len(task.spec.actions)},
                "elapsed_seconds": task.elapsed_seconds, "executed": False,
                "durable": task.durable, "requires_reconciliation": task.requires_reconciliation,
                "pending_mutation": task.pending_mutation, "recovery_attempts": task.recovery_attempts,
                "next_action": "REPORT_RESULT" if task.status == "completed" else
                    "RECONCILE_NATIVE_STATE" if task.status == "recovery_required" else "CONTINUE_TASK",
                "continuation": {"tool": "pad_continue_authoring_task", "arguments": {"task_id": task_id, "revision": task.revision}}
                    if task.status in {"ready", "paused"} else
                    {"tool": "pad_reconcile_authoring_task", "arguments": {"task_id": task_id}}
                    if task.status == "recovery_required" else None,
                "error": task.result.get("error"),
                "verification": {key: task.result.get("data", {}).get(key, False) for key in (
                    "draft_status_verified", "persistence_verified", "visible_persistence_verified")}}

    async def revise(self, task_id, session, revision, spec, preview=True):
        async with self.lock:
            try:
                task = self.load(task_id)
                if task.revision != revision:
                    return self.error("REVISION_CONFLICT", "Read the current task before editing.", task_id)
                if (task.session != session or task.status not in {"ready", "paused"}
                        or task.pending_mutation or task.requires_reconciliation):
                    return self.error("REVISION_BLOCKED", "Only reconciled ready or paused tasks can change.", task_id)
                count = task.verified_actions
                if (type(spec) is not type(task.spec) or spec.name != task.spec.name
                        or spec.actions[:count] != task.spec.actions[:count]):
                    return self.error("PREFIX_IMMUTABLE", "Keep the target, plan type and verified prefix unchanged.", task_id)
                fingerprint = plan_fingerprint(spec)
                if fingerprint == task.fingerprint:
                    return self.view(task_id)
                if preview:
                    return dict(ok=True, dry_run=True, revision=revision, task_id=task_id,
                                unchanged_prefix=count, remaining=len(spec.actions)-count,
                                save_draft=spec.save_draft, verify_persistence=spec.verify_persistence)
                from dataclasses import replace
                updated = replace(task, spec=spec.model_copy(deep=True), fingerprint=fingerprint,
                                  revision=revision+1, result={})
                self.persist(updated)
                self.records[task_id] = updated
                return self.view(task_id)
            except PadError as exc:
                return self.error(exc.code, exc.message, task_id)

    async def advance(self, task_id, session, execute, confirm=False, revision=1):
        # Serialize complete task advances, not just individual UI calls.
        async with self.lock:
            try:
                task = self.load(task_id)
            except PadError as exc:
                return self.error(exc.code, exc.message, task_id)
            if task.revision != revision:
                return self.error("REVISION_CONFLICT", "Read the current revision before confirming.", task_id)
            if task.session != session:
                return self.error("SESSION_CHANGED", "Task authority cannot transfer to another worker session.", task_id)
            if task.status in {"completed", "recovery_required"} or task.requires_reconciliation:
                return self.view(task_id)
            if not confirm:
                return self.error("CONFIRM_REQUIRED", "Confirm authoring this retained plan; local write rules still apply.", task_id)
            task.status = "building"
            started = perf_counter()

            def progress(hwnd, count, evidence=None):
                task.hwnd = hwnd
                task.verified_actions = count
                if evidence is not None:
                    task.evidence = evidence
                    task.pending_mutation = None
                self.persist(task)

            try:
                self.persist(task)  # Write-ahead: failure stops before any native call.
                task.result = await execute(task.spec, task.hwnd, progress)
                if task.result.get("hwnd"):
                    task.hwnd = task.result["hwnd"]
                task.status = ("completed" if task.result.get("authored") else
                               "paused" if task.result.get("paused") else "recovery_required")
                if task.status == "completed":
                    task.pending_mutation = None
            except PadError as exc:
                task.status = "recovery_required"
                task.result = self.error(exc.code, exc.message, task_id)
            except BaseException:
                # Cancellation may arrive after an irreversible native operation.
                task.status = "recovery_required"
                task.result = {"ok": False, "error": {"code": "NATIVE_OUTCOME_UNCERTAIN",
                    "message": "Advance was interrupted. Do not replay without native reconciliation."}}
                raise
            finally:
                task.elapsed_seconds += perf_counter() - started
                try:
                    self.persist(task)
                except PadError as exc:
                    task.status = "recovery_required"
                    task.result = self.error(exc.code, exc.message, task_id)
            return self.view(task_id)

    def before_mutation(self, task_id, operation, hwnd, index):
        task = self.records[task_id]
        task.pending_mutation = {"operation": operation, "hwnd": hwnd, "index": index}
        self.persist(task)

    async def reconcile(self, task_id, session, inspect, confirm=False, evidence_changed=False):
        async with self.lock:
            try:
                task = self.load(task_id)
                if task.status == "completed":
                    return self.view(task_id)
                if not confirm:
                    return self.error("CONFIRM_REQUIRED", "Confirm reconciliation and renewed draft authoring scope for this task.", task_id)
                if task.recovery_attempts >= 3 and not evidence_changed:
                    return self.error("NO_PROGRESS", "Recovery budget exhausted for unchanged evidence. Resolve the reported native blocker first.", task_id)
                if task.status != "recovery_required":
                    return self.view(task_id)
                self.persist(task)
                result = await inspect(task)
                if not result.get("ok"):
                    code = result.get("error", {}).get("code", "RECOVERY_UNVERIFIED")
                    task.recovery_attempts = task.recovery_attempts + 1 if code == task.recovery_failure else 1
                    task.recovery_failure = code
                    task.result = result
                    task.status = "recovery_required"
                    self.persist(task)
                    return self.view(task_id)
                data = result["data"]
                task.hwnd = data["hwnd"]
                task.verified_actions = data["verified_prefix_count"]
                task.evidence = data.get("evidence", task.evidence)
                task.pending_mutation = None
                task.requires_reconciliation = False
                task.session = session
                task.status = "paused" if task.verified_actions else "ready"
                task.recovery_attempts = 0
                task.recovery_failure = None
                task.result = {"data": data.get("verification", {})}
                self.persist(task)
                return self.view(task_id)
            except PadError as exc:
                if task_id in self.records:
                    self.records[task_id].status = "recovery_required"
                return self.error(exc.code, exc.message, task_id)

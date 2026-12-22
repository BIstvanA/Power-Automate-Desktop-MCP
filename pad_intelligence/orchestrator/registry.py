"""In-memory task registry for deterministic MCP continuation."""
from __future__ import annotations

from hashlib import sha256
import json
from threading import RLock
from typing import Any
from uuid import uuid4

from .state import TaskState


TRANSITIONS = {
    "PLANNED": {"AWAITING_APPROVAL", "NEEDS_INPUT", "READY", "BLOCKED", "FAILED", "CANCELLED"},
    "AWAITING_APPROVAL": {"READY", "NEEDS_INPUT", "BLOCKED", "CANCELLED"},
    "READY": {"BUILDING", "NEEDS_INPUT", "BLOCKED", "CANCELLED"},
    "BUILDING": {"VALIDATING", "NEEDS_INPUT", "PAUSED", "RECOVERY_REQUIRED", "BLOCKED", "FAILED", "CANCELLED"},
    "VALIDATING": {"SAVING", "COMPLETED", "RECOVERY_REQUIRED", "BLOCKED", "FAILED", "CANCELLED"},
    "SAVING": {"VERIFYING", "RECOVERY_REQUIRED", "BLOCKED", "FAILED", "CANCELLED"},
    "VERIFYING": {"COMPLETED", "RECOVERY_REQUIRED", "BLOCKED", "FAILED", "CANCELLED"},
    "NEEDS_INPUT": {"AWAITING_APPROVAL", "READY", "BLOCKED", "CANCELLED"},
    "PAUSED": {"READY", "BUILDING", "RECOVERY_REQUIRED", "BLOCKED", "CANCELLED"},
    "RECOVERY_REQUIRED": {"READY", "BLOCKED", "FAILED", "CANCELLED"},
    "BLOCKED": set(),
    "FAILED": set(),
    "COMPLETED": set(),
    "CANCELLED": set(),
}


class TaskRegistry:
    def __init__(self, max_tasks: int = 500):
        self.max_tasks = max_tasks
        self._tasks: dict[str, dict[str, Any]] = {}
        self._lock = RLock()

    @staticmethod
    def plan_hash(request: Any) -> str:
        if hasattr(request, "model_dump"):
            request = request.model_dump(mode="json", exclude={"pad_version"})
        import json
        raw = json.dumps(request, sort_keys=True, ensure_ascii=True, default=str)
        return sha256(raw.encode("utf-8")).hexdigest()

    def create(self, canonical_request: str, compiled: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            task_id = f"task_{uuid4().hex[:12]}"
            state = TaskState(task_id=task_id, canonical_request=canonical_request,
                              plan_hash=self.plan_hash(compiled),
                              lifecycle="PLANNED")
            record = {"state": state, "compiled": compiled}
            self._tasks[task_id] = record
            if len(self._tasks) > self.max_tasks:
                oldest = next(iter(self._tasks))
                del self._tasks[oldest]
            return record

    def get(self, task_id: str) -> dict[str, Any] | None:
        with self._lock:
            return self._tasks.get(task_id)

    def find_equivalent(self, canonical_request: str) -> dict[str, Any] | None:
        with self._lock:
            for record in reversed(list(self._tasks.values())):
                if record["state"].canonical_request == canonical_request:
                    return record
        return None

    def transition(self, task_id: str, lifecycle: str) -> bool:
        with self._lock:
            record = self._tasks.get(task_id)
            if not record:
                return False
            state = record["state"]
            if lifecycle not in TRANSITIONS.get(state.lifecycle, set()):
                return False
            state.lifecycle = lifecycle
            state.record(lifecycle, f"Lifecycle transitioned to {lifecycle}.")
            return True

    def mutation_identity(self, task_id: str, step_id: str) -> str:
        record = self.get(task_id)
        if not record:
            return f"{task_id}:missing:{step_id}"
        state = record["state"]
        return ":".join((task_id, str(state.plan_revision), step_id,
                         str(state.target_flow or ""), str(state.pad_session or "")))

    def journal_mutation(self, task_id: str, step_id: str, status: str,
                         evidence: dict[str, Any] | None = None) -> dict[str, Any]:
        with self._lock:
            record = self._tasks.get(task_id)
            if not record:
                return {"identity": "", "status": "FAILED_BEFORE_MUTATION"}
            state = record["state"]
            identity = self.mutation_identity(task_id, step_id)
            entry = {"identity": identity, "step_id": step_id, "status": status,
                     "evidence": evidence or {}}
            for index, prior in enumerate(state.mutation_journal):
                if prior["identity"] == identity:
                    state.mutation_journal[index] = entry
                    return entry
            state.mutation_journal.append(entry)
            return entry

    def mutation_status(self, task_id: str, step_id: str) -> dict[str, Any] | None:
        record = self.get(task_id)
        if not record:
            return None
        identity = self.mutation_identity(task_id, step_id)
        return next((entry for entry in record["state"].mutation_journal
                     if entry["identity"] == identity), None)

    def fingerprint(self, task_id: str) -> str:
        record = self.get(task_id)
        if not record:
            return sha256(task_id.encode("utf-8")).hexdigest()
        state = record["state"]
        data = {
            "task_id": state.task_id,
            "plan_revision": state.plan_revision,
            "current_step": state.current_operation,
            "verified": len(state.verified_completed_steps),
            "native_fingerprint": state.native_fingerprint,
            "pending_dialog": state.pending_dialog,
            "pending_mutation": state.pending_mutation,
            "last_error": state.last_error,
        }
        raw = json.dumps(data, sort_keys=True, ensure_ascii=True, default=str)
        return sha256(raw.encode("utf-8")).hexdigest()

    def record_attempt(self, task_id: str, *, unchanged: bool) -> bool:
        """Record a shared recovery attempt; return False when the budget is exhausted."""
        record = self.get(task_id)
        if not record:
            return False
        state = record["state"]
        if unchanged:
            state.unchanged_attempts += 1
        else:
            state.recovery_attempts += 1
        if state.recovery_attempts >= 2 or state.unchanged_attempts >= 2:
            state.lifecycle = "RECOVERY_REQUIRED"
            state.last_error = {
                "code": "RECOVERY_BUDGET_EXHAUSTED",
                "message": "Automatic recovery budget exhausted; operator recovery is required.",
            }
            state.pending_mutation = state.pending_mutation or state.current_operation
            return False
        return True

    def compact(self, task_id: str) -> dict[str, Any] | None:
        record = self.get(task_id)
        if not record:
            return None
        state = record["state"]
        compiled = record["compiled"]
        total = len(compiled.get("flow", {}).get("steps", []))
        verified = len(state.verified_completed_steps)
        status = state.lifecycle.lower()
        return {
            "ok": state.lifecycle not in {"BLOCKED", "FAILED", "RECOVERY_REQUIRED", "CANCELLED"},
            "task_id": task_id,
            "plan_revision": state.plan_revision,
            "status": status,
            "progress": {"verified": verified, "total": total},
            "current_step": state.current_operation,
            "required_input": state.missing_input,
            "error": state.last_error,
            "retryable": state.lifecycle in {"NEEDS_INPUT", "PAUSED", "RECOVERY_REQUIRED"}
                        and state.recovery_attempts < 2,
            "next_action": {
                "PLANNED": "APPROVE_PLAN",
                "AWAITING_APPROVAL": "APPROVE_PLAN",
                "READY": "BUILD",
                "BUILDING": "WAIT",
                "VALIDATING": "WAIT",
                "SAVING": "WAIT",
                "VERIFYING": "WAIT",
                "NEEDS_INPUT": "ASK_USER",
                "PAUSED": "RESUME",
                "RECOVERY_REQUIRED": "OPERATOR_RECOVERY",
                "BLOCKED": "OPERATOR_RECOVERY",
                "FAILED": "OPERATOR_RECOVERY",
                "COMPLETED": "REPORT_RESULT",
                "CANCELLED": "REPORT_RESULT",
            }.get(state.lifecycle, "REPORT_RESULT"),
            "fingerprint": self.fingerprint(task_id),
        }

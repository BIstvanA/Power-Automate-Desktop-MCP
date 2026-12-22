"""Serialize native calls; quarantine after a timeout because UIA cannot be safely interrupted."""
import asyncio
import concurrent.futures
import sys
import json
from uuid import uuid4
from datetime import datetime, timezone
from collections import Counter
from time import perf_counter
from enum import Enum
from .models import PadError

class OperationCategory(str, Enum):
    NATIVE = "native"
    PERSISTENCE = "persistence"

# Compatibility for existing internal callers; new callers can declare the category.
PERSISTENCE_OPERATIONS = {"save_flow", "verify_saved_draft", "reopen_flow", "plan_save"}

class Worker:
    def __init__(self, settings, log):
        self.settings, self.log = settings, log
        self.quarantined = False
        self.session = uuid4().hex
        self.outcomes = Counter()
        self.timings = Counter()
        self.lock = asyncio.Lock()
        self.pool = concurrent.futures.ThreadPoolExecutor(max_workers=1, thread_name_prefix="PAD-UIA", initializer=self._init)

    @staticmethod
    def _init():
        if sys.platform == "win32":
            import pythoncom
            pythoncom.CoInitialize()

    @staticmethod
    def _native(fn, args):
        if sys.platform != "win32":
            return fn(*args)
        import win32event
        # Cross-process, per-Windows-session mutex. Do not retry an abandoned mutation.
        mutex = win32event.CreateMutex(None, False, r"Local\PowerAutomateMCP.UIA")
        owned = False
        try:
            status = win32event.WaitForSingleObject(mutex, 500)
            if status == win32event.WAIT_ABANDONED:
                owned = True
                raise PadError("ABANDONED_LOCK", "A prior UI operation was interrupted. Inspect PAD manually before retrying.")
            if status != win32event.WAIT_OBJECT_0:
                raise PadError("BUSY", "Another MCP process is controlling PAD.")
            owned = True
            return fn(*args)
        finally:
            if owned:
                win32event.ReleaseMutex(mutex)
            mutex.Close()

    def event(self, operation, outcome, code=None):
        self.outcomes[(operation, outcome, code)] += 1
        event = dict(session=self.session, operation=operation, outcome=outcome,
                     timestamp=datetime.now(timezone.utc).isoformat(), code=code)
        emit = self.log.info if outcome == "returned" else self.log.warning
        emit("%s", json.dumps(event))

    async def call(self, operation, fn, *args, category=None):
        category = OperationCategory(category or (
            OperationCategory.PERSISTENCE if operation in PERSISTENCE_OPERATIONS else OperationCategory.NATIVE))
        queued = perf_counter()
        async with self.lock:
            self.timings["queue_seconds"] += perf_counter() - queued
            if self.quarantined:
                return {"ok": False, "error": {"code": "QUARANTINED", "message": "Native operation timed out. Inspect PAD and restart this server; do not retry blindly."}}
            started = perf_counter()
            future = asyncio.get_running_loop().run_in_executor(self.pool, self._native, fn, args)
            try:
                timeout = self.settings.operation_timeout_seconds
                if category == OperationCategory.PERSISTENCE:
                    timeout = max(timeout, self.settings.persistence_timeout_seconds)
                result = await asyncio.wait_for(asyncio.shield(future), timeout)
                self.event(operation, "returned")
                return {"ok": True, "data": result}
            except (TimeoutError, asyncio.CancelledError) as exc:
                self.quarantined = True
                future.add_done_callback(lambda f: None if f.cancelled() else f.exception())
                self.event(operation, "uncertain_quarantined", type(exc).__name__)
                if isinstance(exc, asyncio.CancelledError):
                    raise
                return {"ok": False, "error": {"code": "TIMEOUT", "message": "Native operation may still be running. Inspect PAD and restart the MCP process before any more work."}}
            except PadError as exc:
                self.event(operation, "refused", exc.code)
                return {"ok": False, "error": {"code": exc.code, "message": exc.message}}
            except Exception as exc:
                self.event(operation, "failed", type(exc).__name__)
                return {"ok": False, "error": {"code": "NATIVE_ERROR", "message": "Native call failed; UI state may have changed. Re-inspect before retrying."}}
            finally:
                self.timings["calls"] += 1
                self.timings["elapsed_seconds"] += perf_counter() - started

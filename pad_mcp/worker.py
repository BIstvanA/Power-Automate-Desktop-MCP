"""Serialize native calls; quarantine after a timeout because UIA cannot be safely interrupted."""
import asyncio
import concurrent.futures
import sys
from .models import PadError

class Worker:
    def __init__(self, settings, log):
        self.settings, self.log = settings, log
        self.quarantined = False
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

    async def call(self, operation, fn, *args):
        async with self.lock:
            if self.quarantined:
                return {"ok": False, "error": {"code": "QUARANTINED", "message": "Native operation timed out. Inspect PAD and restart this server; do not retry blindly."}}
            future = asyncio.get_running_loop().run_in_executor(self.pool, self._native, fn, args)
            try:
                result = await asyncio.wait_for(asyncio.shield(future), self.settings.operation_timeout_seconds)
                self.log.info("operation=%s outcome=returned", operation)
                return {"ok": True, "data": result}
            except (TimeoutError, asyncio.CancelledError) as exc:
                self.quarantined = True
                future.add_done_callback(lambda f: None if f.cancelled() else f.exception())
                self.log.warning("operation=%s outcome=uncertain_quarantined", operation)
                if isinstance(exc, asyncio.CancelledError):
                    raise
                return {"ok": False, "error": {"code": "TIMEOUT", "message": "Native operation may still be running. Inspect PAD and restart the MCP process before any more work."}}
            except PadError as exc:
                self.log.warning("operation=%s outcome=refused code=%s", operation, exc.code)
                return {"ok": False, "error": {"code": exc.code, "message": exc.message}}
            except Exception as exc:
                self.log.warning("operation=%s outcome=failed class=%s", operation, type(exc).__name__)
                return {"ok": False, "error": {"code": "NATIVE_ERROR", "message": "Native call failed; UI state may have changed. Re-inspect before retrying."}}

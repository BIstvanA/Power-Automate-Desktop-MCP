"""Atomic per-user protected task storage with optimistic concurrency control.

No plaintext fallback. OS file locks are released if a server process crashes.
Only opaque task IDs appear in filenames; payloads are never logged.
"""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import sys
import tempfile

from pad_mcp.checkpoints import Checkpoints
from pad_mcp.config import DATA
from pad_mcp.models import PadError


class ProtectedTaskStore:
    MAX_BYTES = 2_000_000

    def __init__(self, directory=None, seal=None, unseal=None, capacity=64):
        self.directory = Path(directory) if directory is not None else DATA / "authoring-tasks"
        self.seal = seal or Checkpoints._dpapi_seal
        self.unseal = unseal or Checkpoints._dpapi_unseal
        self.capacity = capacity

    def _path(self, task_id):
        if not isinstance(task_id, str) or not re.fullmatch(r"[0-9a-f]{32}", task_id):
            raise PadError("INVALID_TASK_ID", "Require the opaque ID returned by task preparation.")
        return self.directory / (task_id + ".task")

    @contextmanager
    def _locked(self):
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        with (self.directory / ".lock").open("a+b") as stream:
            if stream.seek(0, 2) == 0:
                stream.write(b"0")
                stream.flush()
            stream.seek(0)
            try:
                if sys.platform == "win32":
                    import msvcrt
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise PadError("TASK_STORE_BUSY", "Another server is updating task storage.") from exc
            try:
                yield
            finally:
                stream.seek(0)
                if sys.platform == "win32":
                    msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(stream, fcntl.LOCK_UN)

    def read(self, task_id):
        path = self._path(task_id)
        try:
            with path.open("rb") as stream:
                protected = stream.read(self.MAX_BYTES + 1)
            if len(protected) > self.MAX_BYTES:
                raise ValueError()
            raw = self.unseal(protected)
            if len(raw) > self.MAX_BYTES:
                raise ValueError()
            document = json.loads(raw)
            if (document.get("format") != 1 or document.get("task", {}).get("task_id") != task_id
                    or type(document.get("generation")) is not int or document["generation"] < 1):
                raise ValueError()
            return document
        except FileNotFoundError as exc:
            raise PadError("TASK_NOT_FOUND", "No durable task exists for this ID.") from exc
        except Exception as exc:
            raise PadError("TASK_CHECKPOINT_UNREADABLE", "Task checkpoint is invalid or unavailable to this Windows user.") from exc

    def ids(self):
        if not self.directory.exists():
            return []
        result = []
        for path in self.directory.glob("*.task"):
            if len(result) >= self.capacity:
                raise PadError("TASK_CAPACITY", "Durable task storage exceeds its configured capacity.")
            self._path(path.stem)
            result.append(path.stem)
        return sorted(result)

    def write(self, payload, expected_generation):
        path = self._path(payload["task_id"])
        try:
            with self._locked():
                actual = self.read(payload["task_id"])["generation"] if path.exists() else 0
                if actual != expected_generation:
                    raise PadError("TASK_CHECKPOINT_CONFLICT", "Task changed in another server; reload and reconcile before continuing.")
                if actual == 0 and len(self.ids()) >= self.capacity:
                    completed = [self._path(key) for key in self.ids()
                                 if self.read(key)["task"]["status"] == "completed"]
                    if not completed:
                        raise PadError("TASK_CAPACITY", "All durable task slots are active or unresolved.")
                    min(completed, key=lambda item: item.stat().st_mtime_ns).unlink()
                if actual == 0:
                    for key in self.ids():
                        other = self.read(key)["task"]
                        if other["status"] == "completed":
                            continue
                        if (other["spec"]["name"].casefold() == payload["spec"]["name"].casefold()
                                or payload["hwnd"] and payload["hwnd"] == other["hwnd"]):
                            raise PadError("TARGET_RESERVED", "Another retained task owns this target.")
                generation = actual + 1
                raw = json.dumps({"format": 1, "generation": generation, "task": payload},
                                 sort_keys=True).encode("utf-8")
                if len(raw) > self.MAX_BYTES:
                    raise PadError("TASK_CHECKPOINT_TOO_LARGE", "Task exceeds the protected storage bound.")
                protected = self.seal(raw)
                if len(protected) > self.MAX_BYTES:
                    raise PadError("TASK_CHECKPOINT_TOO_LARGE", "Protected task exceeds the storage bound.")
                fd, temporary = tempfile.mkstemp(prefix=".task-", dir=self.directory)
                try:
                    with os.fdopen(fd, "wb") as stream:
                        stream.write(protected)
                        stream.flush()
                        os.fsync(stream.fileno())
                    os.replace(temporary, path)
                finally:
                    if os.path.exists(temporary):
                        os.unlink(temporary)
                return generation
        except PadError:
            raise
        except Exception as exc:
            raise PadError("TASK_CHECKPOINT_FAILED", "Protected task write failed; no further native operation is permitted.") from exc

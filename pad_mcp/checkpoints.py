"""DPAPI-protected, per-user authoring checkpoint.

A checkpoint is evidence of a previously verified semantic authoring session,
not authorization to run a flow. Restoration always needs current explicit opt-in,
a live native revalidation and a new confirmed reauthorization.
"""
import hashlib
import json
import os
from pathlib import Path
import tempfile

from .config import DATA
from .models import PadError

FORMAT = 1

def snapshot_digest(actions):
    # No raw action text or parameters are ever written to a checkpoint.
    payload = json.dumps(actions, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()

class Checkpoints:
    def __init__(self, directory=None, seal=None, unseal=None):
        self.directory = Path(directory) if directory is not None else DATA / "checkpoints"
        self._seal = seal or self._dpapi_seal
        self._unseal = unseal or self._dpapi_unseal

    @staticmethod
    def _dpapi_seal(data):
        import win32crypt
        return win32crypt.CryptProtectData(data, "PAD semantic checkpoint",
                                           None, None, None, 0)

    @staticmethod
    def _dpapi_unseal(blob):
        import win32crypt
        return win32crypt.CryptUnprotectData(blob, None, None, None, 0)[1]

    def _path(self, name):
        key = hashlib.sha256(name.encode("utf-8")).hexdigest()
        return self.directory / (key + ".checkpoint")

    def record(self, name, version, actions, specs, semantic_proof=None):
        if not actions or len(actions) != len(specs) or len(actions)>200:
            raise PadError("CHECKPOINT_UNVERIFIED", "Action count and authored spec count must match.")
        labels = [a["action"] for a in actions]
        if labels != [s["action"] for s in specs]:
            raise PadError("CHECKPOINT_UNVERIFIED", "Visible action names differ from authored spec names.")
        for spec in specs:
            if spec["action"] == "Display message" and "auto_close_seconds" not in spec["parameters"]:
                raise PadError("CHECKPOINT_BLOCKING", "Display message needs a verified auto-close setting.")
        if semantic_proof is None:
            from .knowledge import KnowledgeBase
            from .semantic import validate
            semantic_proof = validate(KnowledgeBase(), specs, actions)
        checkpoint = {
            "format": FORMAT, "semantic_proof": semantic_proof,
            "name": name,
            "pad_version": version,
            "action_count": len(actions),
            "action_names": labels,
            "visible_sequence_sha256": snapshot_digest(actions),
            "nonblocking_messages": True,
        }
        data = json.dumps(checkpoint, sort_keys=True).encode("utf-8")
        encrypted = self._seal(data)
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        fd, temp = tempfile.mkstemp(prefix=".checkpoint-", dir=self.directory)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(encrypted)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp, self._path(name))
        finally:
            if os.path.exists(temp):
                os.unlink(temp)
        return {"stored": True, "action_count": len(actions), "sha256": checkpoint["visible_sequence_sha256"]}

    def read(self, name):
        path = self._path(name)
        if not path.is_file():
            raise PadError("NO_CHECKPOINT", "No verified semantic checkpoint exists for this flow.")
        try:
            if path.stat().st_size > 65536:
                raise ValueError("Checkpoint exceeds maximum size")
            raw = self._unseal(path.read_bytes())
            data = json.loads(raw.decode("utf-8"))
        except Exception as exc:
            raise PadError("CHECKPOINT_UNREADABLE", "Protected checkpoint is invalid or unavailable to this Windows user.") from exc
        if (not isinstance(data,dict) or data.get("format") != FORMAT
                or data.get("name") != name
                or not isinstance(data.get("pad_version"),str)
                or not isinstance(data.get("action_count"),int)
                or not isinstance(data.get("action_names"),list)
                or not all(isinstance(x,str) for x in data["action_names"])
                or not isinstance(data.get("visible_sequence_sha256"),str)
                or len(data["visible_sequence_sha256"])!=64):
            raise PadError("CHECKPOINT_MISMATCH", "Checkpoint format or exact flow identity mismatch.")
        return data

    def inspect(self, name, version, actions):
        data = self.read(name)
        problems = []
        if not data["pad_version"] or data["pad_version"] != version:
            problems.append("PAD_VERSION_CHANGED")
        if data["action_count"] != len(actions):
            problems.append("ACTION_COUNT_CHANGED")
        if data["action_names"] != [a["action"] for a in actions]:
            problems.append("ACTION_NAMES_CHANGED")
        if data["visible_sequence_sha256"] != snapshot_digest(actions):
            problems.append("VISIBLE_DETAILS_CHANGED")
        if not data.get("nonblocking_messages"):
            problems.append("BLOCKING_MESSAGE_UNVERIFIED")
        return {"semantic_proof": data.get("semantic_proof"), "matches": not problems, "mismatches": problems,
                "checkpoint_action_count": data["action_count"],
                "visible_sequence_sha256": data["visible_sequence_sha256"],
                "note": "Hash of previously visible UI details, not a native PAD flow ID, parameter-level proof or run authorization."}

    def revoke(self, name):
        path = self._path(name)
        try:
            path.unlink(missing_ok=True)
        except OSError as exc:
            raise PadError("CHECKPOINT_REVOKE_FAILED", "Could not invalidate previous execution evidence; do not mutate flow.") from exc

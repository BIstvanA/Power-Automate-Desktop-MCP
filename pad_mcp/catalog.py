"""Observation-only catalog. Never infer PAD action schemas from UI labels."""
import json
import os
import tempfile
from datetime import datetime, timezone
from .config import DATA
from .detection import file_version
from .models import PadError

def now():
    return datetime.now(timezone.utc).isoformat()

def atomic_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".tmp-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)

class Catalog:
    def __init__(self, windows, settings):
        self.windows, self.settings = windows, settings
        self.path = DATA / "catalog" / "observations.json"
        self.entries = {}

    def _load(self):
        if not self.settings.catalog_persistence_enabled or not self.path.exists():
            return
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if data.get("schema_version") != 1 or not isinstance(data.get("entries"), list):
                raise ValueError()
            self.entries = {(e["pad_file_version"], e["category"], e["name"], e["control_type"]): e
                            for e in data["entries"]}
        except (ValueError, KeyError, TypeError, OSError):
            raise PadError("CATALOG_INVALID", "Catalog unreadable; inspect the local JSON file before retrying.") from None

    def refresh(self, pane, category):
        tree = self.windows.subtree(pane)
        version = file_version(tree["window"]["exe"]) or "unknown"
        if self.settings.catalog_persistence_enabled and version == "unknown":
            raise PadError("VERSION_UNKNOWN", "Cannot persist a versioned catalog without a verified executable file version.")
        self._load()
        for node in tree["nodes"][1:]:
            if node["control_type"] in {"TreeItem", "ListItem", "DataItem"} and node["name"] and not node["protected"]:
                key = (version, category, node["name"], node["control_type"])
                self.entries[key] = {"pad_file_version": version, "category": category, "name": node["name"],
                    "control_type": node["control_type"], "observed_at": now(),
                    "status": "observed_candidate", "required_parameters": None, "optional_parameters": None}
        if self.settings.catalog_persistence_enabled:
            atomic_json(self.path, {"schema_version": 1, "entries": list(self.entries.values())})
        return {"observed_version": version, "category": category,
                "total_candidates": len(self.entries), "truncated": tree["incomplete"], "complete": False,
                "note": "Caller-labeled category. UI items may be categories or actions; expand/search and refresh as needed."}

    def search(self, query="", version=None, limit=100):
        self._load()
        found = [e for e in self.entries.values() if query.casefold() in
                 (e["category"]+" "+e["name"]).casefold() and (version is None or e["pad_file_version"] == version)]
        found.sort(key=lambda e: (e["pad_file_version"], e["category"], e["name"]))
        return {"entries": found[:limit], "total_matches": len(found), "complete": False,
                "note": "Previously observed UI candidates, not an exhaustive action library. Refresh on version change."}

    def categories(self):
        self._load()
        return {"categories": sorted({e["category"] for e in self.entries.values()}), "complete": False,
                "note": "Caller-supplied category labels, not a verified list of installed PAD categories."}

    def schema(self, dialog):
        tree = self.windows.subtree(dialog)
        controls = [n for n in tree["nodes"][1:] if n["control_type"] in
                    {"Edit", "ComboBox", "CheckBox", "RadioButton", "Spinner", "List", "ListItem", "Text"}
                    and not n["protected"]]
        return {"window": tree["window"], "fields_and_labels": controls, "truncated": tree["incomplete"],
                "verified_native_schema": False, "required_fields": None, "default_values": None,
                "output_variables": None, "note": "UIA field and label observations only; requiredness, types, defaults and PAD semantics are not inferred."}

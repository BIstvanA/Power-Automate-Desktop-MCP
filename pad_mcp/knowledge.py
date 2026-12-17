"""Read-only, bounded retrieval over the portable PAD Knowledge Base."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

ROUTES = {
    "actions": "11_index/SEARCH_INDEX.json",
    "action_details": "04_actions/PAD_ACTIONS_UNIFIED_COLLECTION.json",
    "selectors": "04_selectors/SELECTOR_INDEX.json",
    "syntax": "05_syntax/PAD_SYNTAX_REFERENCE.json",
    "conditionals": "05_conditional_parameters/PAD_PHASE_05_UNIFIED_COLLECTION.json",
}
MAX_QUERY = 256
MAX_RESULTS = 20


class KnowledgeBase:
    def __init__(self, root: str | Path | None = None):
        self.root = Path(root) if root else self._discover_root()

    @staticmethod
    def _discover_root() -> Path:
        override = os.environ.get("PAD_KNOWLEDGE_BASE_DIR")
        if override:
            return Path(override).expanduser().resolve()
        import sys
        from .config import ROOT
        base = ROOT if getattr(sys, "frozen", False) else ROOT / "releases" / "PowerAutomateMCP"
        return base / "PAD_KnowledgeBase"

    def _load(self, kind: str) -> dict[str, Any]:
        if kind not in ROUTES:
            raise ValueError("Unsupported knowledge category")
        path = self.root / ROUTES[kind]
        if not path.is_file():
            raise FileNotFoundError(f"Knowledge file unavailable: {ROUTES[kind]}")
        if path.stat().st_size > 12_000_000:
            raise ValueError("Knowledge file exceeds safety limit")
        with path.open("r", encoding="utf-8-sig") as handle:
            value = json.load(handle)
        if not isinstance(value, dict):
            raise ValueError("Expected knowledge JSON object")
        return value

    def status(self) -> dict[str, Any]:
        counts = {}
        for key in ROUTES:
            try:
                data = self._load(key)
                counts[key] = len(data.get("records", data.get("actions", [])))
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                counts[key] = {"error": str(exc)}
        return {"ok": all(isinstance(n, int) and n > 0 for n in counts.values()), "counts": counts,
                "read_only": True, "live_verification_performed": False}

    def search(self, query: str, kind: str = "actions", limit: int = 8) -> dict[str, Any]:
        if kind not in ("actions", "selectors", "syntax"):
            return {"ok": False, "error": "Unsupported search kind"}
        if not isinstance(query, str) or not query.strip() or len(query) > MAX_QUERY:
            return {"ok": False, "error": "Query must contain 1-256 characters"}
        if not isinstance(limit, int) or not 1 <= limit <= MAX_RESULTS:
            return {"ok": False, "error": "Limit must be 1-20"}
        try:
            data = self._load(kind)
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            return {"ok": False, "error": str(exc)}
        records = data.get("records", [])
        terms = query.casefold().split()
        ranked = []
        for record in records:
            name = str(record.get("name") or record.get("target") or record.get("id") or "")
            searchable = " ".join(str(record.get(field) or "") for field in
                                  ("name", "target", "category", "description", "automation_id", "example"))
            searchable += " " + " ".join(map(str, record.get("keywords") or []))
            lowered = searchable.casefold()
            score = sum(3 if term in name.casefold() else 1 for term in terms if term in lowered)
            if score:
                ranked.append((score, record))
        ranked.sort(key=lambda pair: (-pair[0], str(pair[1].get("name") or pair[1].get("target") or "")))
        return {"ok": True, "kind": kind, "query": query, "total_matches": len(ranked),
                "results": [record for _, record in ranked[:limit]],
                "note": "Historical knowledge; verify untested fields and selectors before use."}

    def action(self, action_id: str) -> dict[str, Any]:
        if not isinstance(action_id, str) or not action_id.strip() or len(action_id) > 160:
            return {"ok": False, "error": "Invalid action ID"}
        try:
            data = self._load("action_details")
            for item in data.get("actions", []):
                if item.get("action_id") == action_id:
                    return {"ok": True, "action": item, "source": ROUTES["action_details"]}
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            return {"ok": False, "error": str(exc)}
        return {"ok": False, "error": "Action not found"}

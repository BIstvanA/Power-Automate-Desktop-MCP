"""Evidence-aware view of the existing PAD catalogue and authoring capability."""
from __future__ import annotations
from typing import Any
from pad_mcp.knowledge import KnowledgeBase
from pad_mcp.action_resolver import catalogue_coverage, resolve_actions, classify_schema_status


class CapabilityRegistry:
    def __init__(self, knowledge_base: KnowledgeBase | None = None):
        self.knowledge_base = knowledge_base or KnowledgeBase()

    def coverage(self) -> dict[str, Any]:
        try: return catalogue_coverage(self.knowledge_base)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            return {"complete": False, "error": {"code": "KNOWLEDGE_BASE_INVALID", "message": str(exc)}}

    def discover(self, request: str, *, pad_version: str | None = None, limit: int = 20) -> dict[str, Any]:
        coverage = self.coverage()
        if not coverage.get("complete"):
            return {"ok": False, "coverage": coverage, "candidates": [],
                    "error": {"code": "CATALOGUE_COVERAGE_INCOMPLETE",
                              "message": "Catalogue index/detail identity coverage is incomplete."}}
        try: candidates = resolve_actions(self.knowledge_base, request, pad_version=pad_version, limit=limit)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            return {"ok": False, "coverage": coverage, "candidates": [],
                    "error": {"code": "KNOWLEDGE_BASE_INVALID", "message": str(exc)}}
        return {"ok": True, "coverage": coverage, "candidates": candidates,
                "candidate_count": len(candidates),
                "discovery_scope": "all indexed catalogue actions; lexical ranking is not semantic confidence"}

    def inspect(self, action_id: str, *, pad_version: str | None = None) -> dict[str, Any]:
        result = self.knowledge_base.action(action_id)
        if not result.get("ok"): return result
        action = result["action"]
        try:
            index = self.knowledge_base._load("actions").get("records", [])
            matches = [row for row in index if isinstance(row, dict) and row.get("action_id") == action_id]
            if len(matches) != 1:
                return {"ok": False, "error": {"code": "ACTION_IDENTITY_MISMATCH",
                        "message": "Action must have exactly one matching index record."}}
            row = matches[0]
            category = row.get("category") or row.get("category_name")
            if (row.get("name") != action.get("display_name")
                    or row.get("automation_id") != action.get("pad_automation_id")
                    or (category and category != action.get("category_name"))):
                return {"ok": False, "error": {"code": "ACTION_IDENTITY_MISMATCH",
                        "message": "Index and detail action identities disagree."}}
        except (OSError, ValueError, TypeError, KeyError) as exc:
            return {"ok": False, "error": {"code": "KNOWLEDGE_BASE_INVALID", "message": str(exc)}}
        from pad_mcp.schema_registry import inspect_schema
        from pad_mcp.models import PadError
        try:
            registry = inspect_schema(self.knowledge_base, action_id, pad_version)
        except PadError as exc:
            return {"ok": False, "error": {"code": exc.code, "message": exc.message}}
        return {"ok": True, "action": action, "source": result.get("source"),
                "registry": registry,
                "schema_status": classify_schema_status(action),
                "catalog_presence": "verified_in_index_and_detail",
                "adapter_status": "not_authorized_by_catalogue",
                "execution_authorization": "not_granted_by_catalogue"}

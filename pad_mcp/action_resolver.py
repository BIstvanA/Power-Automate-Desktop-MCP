"""Ranked intent resolution over the complete offline PAD action catalogue.

Resolution is discovery, not execution authority. Evidence levels are kept explicit:
catalog entries can be recommended even when their parameter schema is incomplete.
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

from .knowledge import KnowledgeBase
from .authoring import ADAPTERS, ADAPTER_MATURITY

_TOKEN = re.compile(r"[a-z0-9]+", re.I)

def _tokens(value: Any) -> set[str]:
    return set(_TOKEN.findall(str(value or "").casefold()))


def _field_text(action: Mapping[str, Any]) -> str:
    pieces: list[str] = []
    for key in ("display_name", "pad_automation_id", "category_name",
                "catalog_description", "verification_status"):
        pieces.append(str(action.get(key) or ""))
    for key in ("initially_visible_fields", "initially_visible_boolean_options",
                "output_variables", "error_handling", "limitations"):
        values = action.get(key) or []
        if isinstance(values, list):
            for value in values:
                if isinstance(value, Mapping):
                    pieces.extend(str(value.get(k) or "") for k in
                                  ("label", "description_or_help", "direction",
                                   "data_type", "verification_status"))
                else:
                    pieces.append(str(value))
    for key in ("dependencies", "configuration_requirements"):
        value = action.get(key)
        if value is not None:
            pieces.append(str(value))
    return " ".join(pieces)


def classify_schema_status(action: Mapping[str, Any]) -> str:
    status = str(action.get("verification_status") or "").casefold()
    fields = action.get("initially_visible_fields") or []
    options = action.get("initially_visible_boolean_options") or []
    if status in {"blocked", "catalog_documented_configuration_uninspected"}:
        return "unverified"
    if status == "partially_documented":
        return "partial"
    if not fields and not options and status != "verified":
        return "unverified"
    input_fields = [f for f in fields if isinstance(f, Mapping) and f.get("direction") == "input"]
    if status == "verified" and input_fields and all(
        f.get("data_type") and f.get("required") is not None for f in input_fields
    ):
        return "documented"
    return "partial"


def _execution_status(action: Mapping[str, Any]) -> str:
    adapter = ADAPTERS.get(action.get("display_name"))
    if (adapter and action.get("pad_automation_id") == adapter[1]
            and ADAPTER_MATURITY.get(action.get("display_name")) == "native_verified"):
        return "verified_semantic_adapter"
    return "not_verified_for_execution"


def _version_compatibility(action: Mapping[str, Any], pad_version: str | None) -> str:
    if not pad_version:
        return "not_checked"
    # The KB explicitly says the observed version is not an execution requirement.
    # Do not infer incompatibility from the observation date/version.
    if action.get("version_is_execution_requirement") is False:
        return "not_version_gated_by_kb"
    return "unknown"


def _terms(action):
    name = _tokens(action.get("display_name"))
    automation = _tokens(action.get("pad_automation_id"))
    category = _tokens(action.get("category_name"))
    description = _tokens(action.get("catalog_description"))
    details = _tokens(_field_text(action))
    keywords = _tokens(" ".join(action.get("keywords") or []))
    all_terms = name | automation | category | description | details | keywords
    return name, category, description, details - name - category - description, keywords, all_terms


def _score(query_tokens, terms):
    name, category, description, parameters, keywords, all_terms = terms
    matched = query_tokens & all_terms
    if not matched:
        return 0.0, []
    # Deterministic lexical ranking; no ungrounded model confidence.
    name_hits = query_tokens & name
    category_hits = query_tokens & category
    description_hits = query_tokens & description
    parameter_hits = query_tokens & parameters
    keyword_hits = query_tokens & keywords
    score = (
        0.40 * len(name_hits) / max(1, len(query_tokens))
        + 0.20 * len(category_hits) / max(1, len(query_tokens))
        + 0.25 * len(description_hits) / max(1, len(query_tokens))
        + 0.10 * len(parameter_hits) / max(1, len(query_tokens))
        + 0.05 * len(keyword_hits) / max(1, len(query_tokens))
    )
    reasons = []
    if name_hits:
        reasons.append("action name: " + ", ".join(sorted(name_hits)))
    if category_hits:
        reasons.append("category: " + ", ".join(sorted(category_hits)))
    if description_hits:
        reasons.append("description: " + ", ".join(sorted(description_hits)))
    if parameter_hits:
        reasons.append("observed field/output metadata: " + ", ".join(sorted(parameter_hits)))
    if keyword_hits and not reasons:
        reasons.append("catalog keywords: " + ", ".join(sorted(keyword_hits)))
    return min(1.0, score), reasons


def resolve_actions(
    knowledge_base: KnowledgeBase,
    user_request: str,
    pad_version: str | None = None,
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Search the complete catalog and return ranked, evidence-labelled candidates."""
    if not isinstance(user_request, str) or not user_request.strip() or len(user_request) > 512:
        raise ValueError("user_request must contain 1-512 characters")
    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("limit must be between 1 and 50")
    data = knowledge_base._load("action_details")
    indexed = knowledge_base._load("actions").get("records", [])
    details = data.get("actions", [])
    if not isinstance(indexed, list) or not isinstance(details, list) or not indexed or not details:
        raise ValueError("Action catalogue is empty or malformed")
    if any(not isinstance(row, Mapping) for row in indexed + details):
        raise ValueError("Action catalogue contains malformed records")
    by_id = {item.get("action_id"): item for item in details if isinstance(item, Mapping)}
    index_ids = [row.get("action_id") for row in indexed]
    detail_ids = [row.get("action_id") for row in details]
    if (len(indexed) != len(details) or len(by_id) != len(details)
            or len(set(index_ids)) != len(index_ids) or set(index_ids) != set(detail_ids)):
        raise ValueError("Action index/detail count mismatch, missing IDs or duplicate action IDs")
    cached = getattr(knowledge_base, "_ranking_index", None)
    if cached is None or cached[0] is not details or cached[1] is not indexed:
        cached = (details, indexed, {key: _terms(item) for key, item in by_id.items()})
        knowledge_base._ranking_index = cached
    query_tokens = _tokens(user_request)
    candidates: list[dict[str, Any]] = []
    for row in indexed:
        if not isinstance(row, Mapping):
            continue
        action = by_id.get(row.get("action_id"))
        if not action:
            continue
        # Both index and detail identity must agree; never merge mismatched records.
        if (row.get("name") != action.get("display_name")
                or row.get("automation_id") != action.get("pad_automation_id")):
            raise ValueError(f"Conflicting action identity for KB action {row.get('action_id')}")
        indexed_category = row.get("category") or row.get("category_name")
        detail_category = action.get("category_name")
        if indexed_category and detail_category and indexed_category != detail_category:
            raise ValueError(f"Conflicting action category for KB action {row.get('action_id')}")
        score, reasons = _score(query_tokens, cached[2][row["action_id"]])
        if score <= 0:
            continue
        version_status = _version_compatibility(action, pad_version)
        if version_status == "incompatible":
            score *= 0.5
            reasons.append("PAD version incompatibility reported by knowledge base")
        elif version_status == "unknown":
            reasons.append("PAD version compatibility is unknown")
        candidates.append({
            "action_id": action["action_id"],
            "automation_id": action["pad_automation_id"],
            "display_name": action["display_name"],
            "category": action.get("category_name"),
            "description": action.get("catalog_description"),
            "match_reason": reasons,
            "schema_status": classify_schema_status(action),
            "adapter_status": _execution_status(action),
            "execution_status": _execution_status(action),
            "execution_authorization": "not_granted_by_catalogue",
            "verification_status": action.get("verification_status"),
            "version_status": version_status,
            "confidence": round(score, 4),
            "confidence_kind": "lexical_match_score_not_probability",
            "observed_input_fields": [
                {"label": f.get("label"), "automation_id": f.get("ui_automation_id"),
                 "control_type": f.get("control_type"), "description": f.get("description_or_help"),
                 "data_type": f.get("data_type"), "required": f.get("required")}
                for f in (action.get("initially_visible_fields") or [])
                if isinstance(f, Mapping) and f.get("direction") == "input"
            ],
            "observed_outputs": action.get("output_variables") or [],
            "limitations": action.get("limitations") or [],
            
        })
    candidates.sort(key=lambda x: (-x["confidence"], x["display_name"].casefold(), x["action_id"]))
    return candidates[:limit]


def catalogue_coverage(knowledge_base: KnowledgeBase) -> dict[str, Any]:
    """Report exact index/detail coverage without claiming universal PAD coverage."""
    index = knowledge_base._load("actions").get("records", [])
    details_data = knowledge_base._load("action_details")
    details = details_data.get("actions", [])
    ids = [row.get("action_id") for row in index if isinstance(row, Mapping)]
    detail_ids = [row.get("action_id") for row in details if isinstance(row, Mapping)]
    details_by_id = {row.get("action_id"): row for row in details if isinstance(row, Mapping)}
    identity_matches = sum(
        1 for row in index if isinstance(row, Mapping)
        and row.get("action_id") in details_by_id
        and row.get("name") == details_by_id[row.get("action_id")].get("display_name")
        and row.get("automation_id") == details_by_id[row.get("action_id")].get("pad_automation_id")
    )
    return {
        "indexed_actions": len(index),
        "detail_records": len(details),
        "unique_index_ids": len(set(ids)),
        "unique_detail_ids": len(set(detail_ids)),
        "matched_records": len(set(ids) & set(detail_ids)),
        "identity_matched_records": identity_matches,
        "complete": bool(index) and bool(details)
                    and len(index) == len(details) == len(set(ids)) == len(set(detail_ids))
                    and set(ids) == set(detail_ids) and identity_matches == len(index),
        "scope": details_data.get("scope"),
        "verification_status_counts": details_data.get("verification_status_counts", {}),
        "note": "Catalog coverage does not imply complete parameter schemas or execution verification.",
    }

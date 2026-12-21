import json
from pathlib import Path

import pytest

from pad_mcp.knowledge import KnowledgeBase
from pad_mcp.action_resolver import resolve_actions, catalogue_coverage


def _kb(tmp_path: Path, actions: list[dict], details: list[dict]) -> KnowledgeBase:
    index_path = tmp_path / "11_index" / "SEARCH_INDEX.json"
    detail_path = tmp_path / "04_actions" / "PAD_ACTIONS_UNIFIED_COLLECTION.json"
    index_path.parent.mkdir(parents=True)
    detail_path.parent.mkdir(parents=True)
    index_path.write_text(json.dumps({"records": actions}), encoding="utf-8")
    detail_path.write_text(json.dumps({"actions": details, "scope": "test fixture"}), encoding="utf-8")
    return KnowledgeBase(tmp_path)


def _pair(action_id, name, category, description, automation=None, status="partially_documented"):
    automation = automation or f"{category}.{name.replace(' ', '')}"
    index = {"action_id": action_id, "name": name, "category": category,
             "description": description, "automation_id": automation,
             "keywords": [name.lower(), category.lower(), description.lower()]}
    detail = {"action_id": action_id, "display_name": name, "category_name": category,
              "pad_automation_id": automation, "catalog_description": description,
              "verification_status": status, "initially_visible_fields": [],
              "initially_visible_boolean_options": [], "output_variables": [],
              "limitations": ["Not configured or executed"]}
    return index, detail


def test_catalogue_coverage_counts_unique_index_and_detail_records(tmp_path):
    pairs = [_pair(f"id-{i}", f"Action {i}", "Files", f"Handles file {i}") for i in range(619)]
    kb = _kb(tmp_path, [p[0] for p in pairs], [p[1] for p in pairs])
    coverage = catalogue_coverage(kb)
    assert coverage["complete"] is True
    assert coverage["indexed_actions"] == 619
    assert coverage["matched_records"] == 619


def test_resolver_returns_action_outside_five_semantic_adapters(tmp_path):
    pair = _pair("id-1", "Create workbook", "Excel", "Creates an Excel workbook")
    kb = _kb(tmp_path, [pair[0]], [pair[1]])
    results = resolve_actions(kb, "create Excel workbook")
    assert results
    assert results[0]["display_name"] == "Create workbook"
    assert results[0]["execution_status"] == "not_verified_for_execution"
    assert results[0]["execution_authorization"] == "not_granted_by_catalogue"


def test_category_and_description_matching(tmp_path):
    pair = _pair("id-1", "Upload document", "SharePoint", "Uploads a document to a library")
    kb = _kb(tmp_path, [pair[0]], [pair[1]])
    assert resolve_actions(kb, "SharePoint")[0]["action_id"] == "id-1"
    assert resolve_actions(kb, "uploads document library")[0]["action_id"] == "id-1"


def test_ambiguous_request_returns_multiple_ranked_candidates(tmp_path):
    pairs = [
        _pair("id-1", "Get file", "OneDrive", "Gets a file by path"),
        _pair("id-2", "Get file metadata", "SharePoint", "Gets file metadata"),
    ]
    kb = _kb(tmp_path, [p[0] for p in pairs], [p[1] for p in pairs])
    results = resolve_actions(kb, "get file", limit=10)
    assert len(results) == 2
    assert results[0]["confidence"] >= results[1]["confidence"]


def test_unverified_schema_never_becomes_executable_or_invents_fields(tmp_path):
    pair = _pair("id-1", "Send email", "Outlook", "Sends an email",
                 status="catalog_documented_configuration_uninspected")
    kb = _kb(tmp_path, [pair[0]], [pair[1]])
    result = resolve_actions(kb, "send email")[0]
    assert result["schema_status"] == "unverified"
    assert result["observed_input_fields"] == []
    assert result["execution_authorization"] == "not_granted_by_catalogue"


def test_version_not_inferred_as_incompatible_from_observation_version(tmp_path):
    pair = _pair("id-1", "Open browser", "Browser", "Opens a browser")
    pair[1]["version_is_execution_requirement"] = False
    kb = _kb(tmp_path, [pair[0]], [pair[1]])
    result = resolve_actions(kb, "open browser", pad_version="99.0")[0]
    assert result["version_status"] == "not_version_gated_by_kb"


@pytest.mark.parametrize("query,limit", [("", 1), ("x" * 513, 1), ("valid", 0), ("valid", 51)])
def test_resolver_rejects_invalid_inputs(tmp_path, query, limit):
    pair = _pair("id-1", "Action", "Category", "Description")
    kb = _kb(tmp_path, [pair[0]], [pair[1]])
    with pytest.raises(ValueError):
        resolve_actions(kb, query, limit=limit)


def test_empty_catalogue_is_not_reported_as_complete(tmp_path):
    kb = _kb(tmp_path, [], [])
    assert catalogue_coverage(kb)["complete"] is False
    with pytest.raises(ValueError, match="empty or malformed"):
        resolve_actions(kb, "anything")


def test_conflicting_index_identity_is_rejected(tmp_path):
    pair = _pair("id-1", "Create workbook", "Excel", "Creates an Excel workbook")
    wrong_index = dict(pair[0], automation_id="Other.Automation")
    kb = _kb(tmp_path, [wrong_index], [pair[1]])
    with pytest.raises(ValueError, match="Conflicting action identity"):
        resolve_actions(kb, "create workbook")

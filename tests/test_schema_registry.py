import pytest
from pad_intelligence.knowledge.capabilities import CapabilityRegistry
from pad_mcp.knowledge import KnowledgeBase
from pad_mcp.models import PadError
from pad_mcp.schema_registry import inspect_schema, compile_inputs, schema
from pad_mcp.semantic import catalog, resolve


def test_all_records_project_without_promoting_evidence():
    kb = KnowledgeBase()
    records = catalog(kb)
    rows = [schema(resolve(records, r["action_id"])) for r in kb._load("actions")["records"]]
    assert len(rows) == 619
    assert all(r["schema_evidence"]["executed"] is None for r in rows)
    assert all(not r["execution_eligible"] for r in rows)


def test_intelligence_and_draft_share_unknowns():
    kb = KnowledgeBase()
    info = inspect_schema(kb, "Folder.GetFiles", "2.75.152.26342")
    assert info["version_comparison"] == "same"
    assert info["schema_evidence"]["version_compatibility"] is None
    assert info["outputs"] and info["parameters"][0]["required"] is None
    result = CapabilityRegistry(kb).inspect(info["action_id"], pad_version="other")
    assert result["registry"]["version_comparison"] == "different"
    assert result["registry"]["inputs"] == info["inputs"]


def test_reject_conflicts_and_future_formats():
    kb = KnowledgeBase()
    item = kb._load("action_details")["actions"][0]
    with pytest.raises(PadError):
        schema(dict(item, schema_version="future"))
    item["category_name"] = "conflicting"
    with pytest.raises(PadError):
        inspect_schema(kb, item["action_id"])


def test_conditional_identity_and_synthetic_constraints():
    kb = KnowledgeBase()
    row = kb._load("conditionals")["actions"][0]
    assert inspect_schema(kb, row["action_id"])["conditional_observation"] == row
    row["display_name"] = "conflict"
    with pytest.raises(PadError):
        inspect_schema(kb, row["action_id"])
    info = inspect_schema(kb, "Folder.GetFiles")
    field = next(f for f in info["parameters"] if f["label"] == "Folder")
    field.update(required=True, allowed_values=["example"])
    for params in ({}, {"Folder": "other"}):
        with pytest.raises(PadError):
            compile_inputs(info, params)
    assert compile_inputs(info, {"Folder": "example"})[0].operation == "text"

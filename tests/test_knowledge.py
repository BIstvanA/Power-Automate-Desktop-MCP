import asyncio
import server
from pad_mcp.knowledge import KnowledgeBase


def test_search_and_lookup():
    data = asyncio.run(server.pad_kb_search("Launch Excel", limit=1))
    assert data["total_matches"] >= 1 and len(data["results"]) == 1
    row = data["results"][0]
    assert row["name"] == "Launch Excel"
    record = asyncio.run(server.pad_kb_get_action(row["action_id"]))["action"]
    assert record["display_name"] == row["name"] and record["verification_status"]


def test_complete_index():
    kb = KnowledgeBase()
    index = kb._load("actions")["records"]
    actions = kb._load("action_details")["actions"]
    assert len(index) == len(actions) > 0
    assert {r["action_id"] for r in index} == {r["action_id"] for r in actions}
    assert asyncio.run(server.pad_get_capabilities())["knowledge_base"]["counts"]["actions"] == len(index)


def test_no_match_and_unavailable(tmp_path):
    kb = KnowledgeBase()
    assert not kb.search("  ")["ok"]
    assert kb.search("no-such-action-xyz")["total_matches"] == 0
    assert not kb.action("../invalid")["ok"]
    assert not KnowledgeBase(tmp_path).search("excel")["ok"]

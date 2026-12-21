import asyncio
from types import SimpleNamespace
import server
from pad_mcp.inspection import outline
from pad_mcp.windows import Windows
from pad_mcp.models import Settings


def sample(names, complete=True):
    return {"actions": [{"index": n, "action": name, "visible_details": ["private"]}
                        for n, name in enumerate(names, 1)],
            "action_count": len(names), "subflow_count": 1, "error_count": 0,
            "complete_single_subflow": complete}


def test_nine_actions():
    data = outline(sample(["Set variable"] * 3 + ["Invoke web service", "If", "If",
                                                  "Display message", "End", "End"]))
    assert [r["depth"] for r in data["actions"]] == [0,0,0,0,0,1,2,1,0]
    assert data["actions"][6]["parent_index"] == 6
    assert not data["incomplete"] and "private" not in repr(data)


def test_partial():
    report = outline(sample(["End", "If", "Else", "Else if"], False))
    assert report["warnings"] == ["incomplete_or_multiple_subflows", "unmatched_boundary:1",
                                  "branch_after_else:4", "unclosed_if:2"]


def test_native_folder_file_and_error_blocks():
    report = outline(sample([
        "If folder exists", "Stop flow", "End", "On block error", "For each",
        "If file exists", "Next loop", "End", "End", "End",
    ]))
    assert not report["incomplete"]
    assert [row["parent_index"] for row in report["actions"]] == [
        None, 1, None, None, 4, 5, 6, 5, 4, None,
    ]


def test_registry():
    result = asyncio.run(server.pad_tool_inventory(True))
    assert result["count"] == len(asyncio.run(server.mcp.list_tools()))
    assert all(t["effect"] != "unclassified" and "inputSchema" in t for t in result["tools"])
    assert all("inputSchema" not in t for t in asyncio.run(server.pad_tool_inventory())["tools"])


def test_reasons(monkeypatch):
    w = Windows(Settings())
    monkeypatch.setattr(w, "record", lambda *args: {})
    leaf = SimpleNamespace(children=lambda: [])
    branch = SimpleNamespace(children=lambda: [leaf])
    root = SimpleNamespace(children=lambda: [branch, leaf])
    assert w.walk(root, {}, limit=1)["reasons"] == ["node_limit"]
    assert w.walk(root, {}, depth=1)["reasons"] == ["depth_limit"]
    assert w.walk(root, {})["reasons"] == []
    assert w.walk(SimpleNamespace(children=lambda: None), {})["reasons"] == ["children_unavailable"]

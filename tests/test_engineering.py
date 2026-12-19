import pytest
from pad_mcp.discovered import DiscoveredAuthoring, FieldBinding
from pad_mcp.models import PadError
from pad_intelligence.agents.architect import FlowArchitectAgent
from pad_intelligence.models import TaskRequest


def test_preflight_rejects_late_ambiguity_before_edit():
    editor = DiscoveredAuthoring(None, None)
    fields = [dict(automation_id="box", name=n, control_type="Edit") for n in ("A", "B")]
    editor._fields = lambda dialog: fields
    bindings = [FieldBinding(automation_id="box", name=n, operation="text", value="abc")
                for n in ("A", "B")]
    editor._preflight(None, bindings)
    fields.append(fields[-1])
    with pytest.raises(PadError):
        editor._preflight(None, bindings)


def test_excel_listing_retained():
    ops = FlowArchitectAgent().decompose(TaskRequest(
        request="Create a folder named Reports, then list Excel files and move them into Reports."))
    assert [op.operation_id for op in ops] == ["create_folder", "list_files", "move_files"]
    assert "list_files" in ops[-1].depends_on


def test_scopes_and_flat_bridge():
    from pad_intelligence.models import FlowSpec
    from pad_intelligence.planning.structure import analyze
    from pad_intelligence.agents.builder import BuilderAgent
    def node(key, **kw):
        return dict(step_id=key, purpose=key, **kw)
    flow = FlowSpec(name="Example", objective="branch", steps=[
        node("condition", structural_kind="if", expression="predicate"),
        node("produce", parent_id="condition", expected_outputs=["Result"]),
        node("fallback", parent_id="condition", structural_kind="else"),
        node("read", parent_id="fallback", expression="%Result%", depends_on=["produce"]),
        node("outside", expression="%Result%"),
        node("late", parent_id="condition")])
    analysis = analyze(flow)
    assert analysis["structural_errors"] == ["late:invalid_parent"]
    assert analysis["dataflow_errors"] == ["read:dependency_out_of_scope",
        "read:undefined_variable", "outside:undefined_variable"]
    with pytest.raises(ValueError):
        BuilderAgent().to_native_spec(flow)


def test_review_does_not_trust_runtime_claims():
    from pad_intelligence.models import FlowSpec
    from pad_intelligence.planning.review import review
    from pad_mcp.knowledge import KnowledgeBase
    from pad_mcp.schema_registry import inspect_schema
    kb = KnowledgeBase()
    item = inspect_schema(kb, "Folder.GetFiles")
    flow = FlowSpec(name="Lab", objective="list", steps=[dict(step_id="list", purpose="list",
        action_id=item["action_id"], automation_id=item["automation_id"], category=item["category"],
        display_name=item["name"], lifecycle="executed", schema_status="verified")])
    report = review(flow, kb, dict(actions=[{"action": item["name"]}],
                                  complete_single_subflow=True, error_count=0))
    assert report["gates"]["designer"] == "visible_sequence_matches"
    assert report["gates"]["schema"] == "incomplete"
    assert report["gates"]["runtime"] == "unobserved"
    assert not report["execution_authorized"]
    flow.steps[0].category = "incorrect"
    assert review(flow, kb)["gates"]["schema"] == "failed"


def test_snapshot_comparison(monkeypatch):
    import asyncio
    import server
    from pad_intelligence.models import FlowSpec
    flow = FlowSpec(name="Lab", objective="inspect")
    state = dict(title="Power Automate | Lab", actions=[], error_count=0, complete_single_subflow=True)
    async def inventory(*args):
        return {"ok": True, "data": state}
    monkeypatch.setattr(server.worker, "call", inventory)
    monkeypatch.setattr(server, "_review_snapshots", {})
    first = asyncio.run(server.pad_review_plan(flow, 1))
    state["actions"].append({"action": "Wait"})
    second = asyncio.run(server.pad_review_plan(flow, 1, first["snapshot"]["token"]))
    assert not second["comparison"]["visible_actions_match"]
    assert not second["snapshot"]["restorable"]


def test_events_do_not_log_arguments():
    import asyncio
    from unittest.mock import Mock
    from pad_mcp.worker import Worker
    from pad_mcp.models import Settings
    log = Mock()
    worker = Worker(Settings(), log)
    worker._native = lambda fn, args: fn(*args)
    asyncio.run(worker.call("inspect", str, "private-value"))
    assert "private-value" not in str(log.mock_calls)
    assert worker.outcomes["inspect", "returned", None] == 1


def test_preview_assertions(monkeypatch):
    import asyncio
    import server
    async def read(*args):
        return {"ok": True, "data": {"outputs": {"TestValue": "private", "RandomNumber": "2"}}}
    monkeypatch.setattr(server.worker, "call", read)
    result = asyncio.run(server.pad_read_test_outputs(1, True, {
        "TestValue": "private", "RandomNumber": "3", "ButtonPressed": "OK"}))
    assert result["data"]["checks"] == {"TestValue": "match", "RandomNumber": "mismatch",
                                        "ButtonPressed": "missing"}
    assert "private" not in str(result) and not result["data"]["all_match"]


def test_nested_draft_sequence():
    from pad_intelligence.models import FlowSpec
    from pad_intelligence.planning.review import review
    from pad_mcp.knowledge import KnowledgeBase
    from pad_mcp.schema_registry import inspect_schema
    kb = KnowledgeBase()
    def node(key, native, params, kind=None, parent=None):
        a = inspect_schema(kb, native)
        return dict(step_id=key, automation_id=native, purpose=key, category=a["category"],
                    action_id=a["action_id"], display_name=a["name"], parent_id=parent,
                    structural_kind=kind, parameters={k:dict(value=v, source="fixture")
                                                       for k,v in params.items()})
    flow = FlowSpec(name="Lab", objective="nested", steps=[
        node("outer","LanguageConstructs.Loop",{"Start from":"1","End to":"3","Increment by":"1"},"loop"),
        node("branch","LanguageConstructs.If",{"First operand":"1","Second operand":"1"},"if","outer"),
        node("text","Text.Trim",{"Text to trim":"value"},parent="branch")])
    sequence = review(flow,kb)["draft_sequence"]
    assert sequence["expected_rows"] == ["Loop","If","Trim text","End","End"]
    assert [s["before_end"] for s in sequence["operations"]] == [None,2,3]
    flow.steps[1].expression = "uncompiled"
    assert not review(flow,kb)["draft_sequence"]["available"]


def test_resume_reopen_compares_full_rows_and_never_closes_again():
    from types import SimpleNamespace
    from pad_mcp.authoring import Authoring, TITLE
    from pad_mcp.models import Settings
    from pad_mcp.checkpoints import snapshot_digest
    name = "MCP_Test_Lab"
    rows = [{"action":"Loop","index":1}]
    author = Authoring(SimpleNamespace(list_windows=lambda:[{"title":TITLE+name}]),
                       Settings(ui_write_enabled=True,writable_title_prefixes=[TITLE+name]))
    author.pending_reopens[1,name] = (5,10,TITLE+name,"v",snapshot_digest(rows))
    author._designer = lambda h: (None,dict(pid=6,process_created=11,pad_version="v"),name)
    author.reopen = lambda *a: dict(hwnd=2,complete_single_subflow=True,error_count=0,
                                     actions=rows,action_count=1)
    assert author.verify_reopen(1,name,True,False)["resume_reopen"]
    rows[0]["action"]="changed"
    with pytest.raises(PadError, match="inventory"):
        author.verify_reopen(1,name,False,True)
    rows[0]["action"]="Loop"
    result=author.verify_reopen(1,name,False,True)
    assert result["visible_persistence_verified"] and not result["execution_provenance_restored"]
def test_nested_insertion_checks_both_sides():
    from pad_mcp.discovered import inserted_rows
    from pad_mcp.inspection import outline
    def rows(*names):
        return [dict(action=n, index=i) for i, n in enumerate(names, 1)]
    old = rows("Loop", "End", "If", "End")
    new = rows("Loop", "If", "End", "End", "If", "End")
    assert inserted_rows({"before_end": 2}, old, new) == new[1:3]
    result = outline(dict(actions=new, complete_single_subflow=True, action_count=6,
                          subflow_count=1, error_count=0))
    assert result["actions"][1]["parent_index"] == 1 and not result["warnings"]
    new[-1]["detail"] = "changed"
    assert not inserted_rows({"before_end": 2}, old, new)



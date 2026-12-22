import asyncio
import server
from pad_intelligence.orchestrator import mixed
from pad_intelligence.orchestrator.tasks import AuthoringTasks
from pad_mcp.schema_registry import inspect_schema
from pad_mcp.authoring import TITLE
from pad_mcp.action_resolver import resolve_actions
from pad_mcp.knowledge import KnowledgeBase


def plan():
    def node(key, native, params, kind=None, parent=None):
        a = inspect_schema(server.knowledge, native)
        return dict(step_id=key, automation_id=native, purpose=key, category=a["category"],
                    action_id=a["action_id"], display_name=a["name"], parent_id=parent,
                    structural_kind=kind, parameters={k:dict(value=v, source="fixture")
                                                       for k,v in params.items()})
    return mixed.MixedDraft(name="MCP_Test_Nested", objective="nested", steps=[
        node("outer","LanguageConstructs.Loop",{"Start from":"1","End to":"3","Increment by":"1"},"loop"),
        node("branch","LanguageConstructs.If",{"First operand":"1","Second operand":"1"},"if","outer"),
        node("text","Text.Trim",{"Text to trim":"value"},parent="branch")])


def test_nested_revise_and_continue(monkeypatch):
    spec = plan()
    tasks = AuthoringTasks()
    monkeypatch.setattr(server.pad_orchestrator, "tasks", tasks)
    author = server.author
    editor = server.discovered
    meta = dict(hwnd=77, title=TITLE+spec.name, pid=1, process_created=2, pad_version="v")
    rows, calls = [], []
    def snapshot(*args):
        return dict(actions=[dict(index=i,action=name) for i,name in enumerate(rows,1)],
                    complete_single_subflow=True, action_count=len(rows), error_count=0)
    monkeypatch.setattr(author, "_designer", lambda *a: (None,meta,spec.name))
    monkeypatch.setattr(author, "_dialog", lambda *a: None)
    monkeypatch.setattr(author, "_snapshot", snapshot)
    monkeypatch.setattr(server.native_library, "list_categories", lambda *a:
                        [dict(name=s.category,category_id=s.category) for s in spec.steps])
    def begin(hwnd, category, key, dry, confirm, before_end, expected_evidence):
        assert expected_evidence == author.task_evidence(meta,snapshot())
        calls.append(before_end)
        return {"dialog_open":True}
    def commit(hwnd, bindings, *args):
        item = spec.steps[len(calls)-1]
        if len(calls)==3:
            assert bindings[0].value == "updated"
        at = calls[-1]-1 if calls[-1] else len(rows)
        rows[at:at] = [item.display_name] + (["End"] if item.structural_kind else [])
        return dict(verified_ui_sequence=True, after=snapshot())
    monkeypatch.setattr(editor, "begin", begin)
    monkeypatch.setattr(editor, "commit", commit)
    monkeypatch.setattr(author, "save", lambda *a: dict(draft_status_verified=True))
    async def worker(op, fn, *args, **kwargs):
        return dict(ok=True,data=fn(*args))
    monkeypatch.setattr(server.worker, "call", worker)
    async def run():
        key = (await server.pad_prepare_authoring_task(spec,77))["task_id"]
        assert (await server.pad_continue_authoring_task(key,True,1))["status"] == "paused"
        changed = spec.model_copy(deep=True)
        changed.steps[0].parameters["End to"].value = "4"
        assert (await server.pad_revise_authoring_task(key,1,changed,False))["error"]["code"] == "PREFIX_IMMUTABLE"
        changed = spec.model_copy(deep=True)
        changed.steps[-1].parameters["Text to trim"].value = "updated"
        assert (await server.pad_revise_authoring_task(key,1,changed))["dry_run"]
        assert (await server.pad_revise_authoring_task(key,1,changed,False))["revision"] == 2
        assert (await server.pad_continue_authoring_task(key,True))["error"]["code"] == "REVISION_CONFLICT"
        done = await server.pad_continue_authoring_task(key,True,revision=2)
        assert done["status"] == "completed" and done["verification"]["draft_status_verified"]
        assert calls == [None,2,3]
        assert rows == ["Loop","If","Trim text","End","End"]
    asyncio.run(run())


def test_rank_cache_invalidates():
    kb = KnowledgeBase()
    first = resolve_actions(kb,"Launch Excel")
    prior = kb._ranking_index
    assert resolve_actions(kb,"Launch Excel") == first
    kb.clear_cache("action_details")
    assert resolve_actions(kb,"Launch Excel") == first
    assert kb._ranking_index is not prior


def test_batch_exact_and_lexical():
    result = asyncio.run(server.pad_discover_batch(["Wait", "LanguageConstructs.Wait", "Launch Excel", "Excel workbook"]))
    assert result["ok"] and not result["execution_authorized"]
    assert result["matches"][0] == result["matches"][1]
    assert result["matches"][3]["match"] == "lexical"
    assert len(result["schemas"]) == len({c["action_id"] for m in result["matches"] for c in m["candidates"]})


def test_profiles_remove_registered_tools():
    import os
    import subprocess
    import sys
    for profile in ("diagnostics", "discovery", "professional"):
        code = ("import server, asyncio; names={t.name for t in asyncio.run(server.mcp.list_tools())}; "
                "assert 'pad_discover_batch' in names and 'pad_apply_ui_change' not in names; "
                "assert ('pad_continue_authoring_task' in names) == (server.TOOL_PROFILE == 'professional')")
        subprocess.run([sys.executable, "-c", code], env=dict(os.environ, PAD_MCP_PROFILE=profile), check=True)


def test_switch_cases_compile_to_shared_end():
    spec = plan()
    def node(key, native, kind, parent=None, expression=None):
        info = inspect_schema(server.knowledge, native)
        return dict(step_id=key, automation_id=native, purpose=key, category=info["category"],
                    action_id=info["action_id"], display_name=info["name"], structural_kind=kind,
                    parent_id=parent, expression=expression)
    body = spec.steps[-1].model_dump()
    body["parent_id"] = "case"
    spec = mixed.MixedDraft(name=spec.name, objective="branch", steps=[
        node("switch", "LanguageConstructs.Switch", "switch", expression="Ready"),
        node("case", "LanguageConstructs.Case", "case", "switch", "Ready"),
        body])
    compiled = mixed.compile_draft(spec, server.knowledge)
    assert compiled["expected_rows"] == ["Switch", "Case", "Trim text", "End"]
    assert [op["before_end"] for op in compiled["operations"]] == [None, 2, 3]
    assert compiled["operations"][1]["bindings"][0].name == "Value to compare"


def test_multi_reopen_rejects_changed_subflow_fingerprint(monkeypatch):
    from types import SimpleNamespace
    import pytest
    from pad_mcp.authoring import Authoring
    from pad_mcp.models import PadError
    name = "MCP_Test_Multi"
    author = object.__new__(Authoring)
    key = (77, name)
    expected = {"Main": "main", "Helper": "helper"}
    author.pending_multi_reopens = {key: (1, 2, "v", expected)}
    author.uncertain_multi_saves = {key}
    author.windows = SimpleNamespace(list_windows=lambda: [])
    author.reopen = lambda *args: {"hwnd": 78}
    author._designer = lambda hwnd: (None, dict(pid=3, process_created=4, pad_version="v"), name)
    author._multi_subflow_inventory = lambda hwnd: {**expected, "Helper": "changed"}
    with pytest.raises(PadError, match="fingerprints"):
        author.save_reopen_multi(77, name, True)
    assert key in author.pending_multi_reopens
    author._multi_subflow_inventory = lambda hwnd: expected
    result = author.save_reopen_multi(77, name, True)
    assert result["visible_persistence_verified"]
    assert result["execution_provenance_restored"] is False
    assert key not in author.pending_multi_reopens


def test_compound_and_lowers_to_nested_if_with_explicit_operators():
    spec = plan()
    spec.steps[1].parameters = {}
    compiled = mixed.compile_conjunction(spec, "branch", [
        mixed.Comparison(first="1", operator="Equal to (=)", second="1"),
        mixed.Comparison(first="2", operator="Greater than (>)", second="1"),
    ], server.knowledge)
    sequence = mixed.compile_draft(compiled, server.knowledge)
    assert sequence["expected_rows"] == ["Loop", "If", "If", "Trim text", "End", "End", "End"]
    assert [op["operator"] for op in sequence["operations"][1:3]] == ["Equal to (=)", "Greater than (>)"]

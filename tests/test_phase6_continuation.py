"""Protocol and fault injection tests; native behavior is explicitly mocked."""
import asyncio
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import server
from mcp.shared.memory import create_connected_server_and_client_session
from pad_intelligence.orchestrator.tasks import AuthoringTasks
from pad_mcp.authoring import FlowSpec
from pad_mcp.worker import Worker


def spec(**kwargs):
    return FlowSpec(name="MCP_Test_Continuation", actions=[
        {"action": "Wait", "parameters": {"seconds": "1"}},
        {"action": "Wait", "parameters": {"seconds": "2"}},
    ], **kwargs)


def fake_native(monkeypatch):
    rows, calls = [], []

    async def call(operation, fn, *args, **kwargs):
        calls.append(operation)
        if operation == "plan_create":
            data = {"hwnd": 77}
        elif operation == "plan_add":
            assert args[-1] == len(rows)
            rows.append(args[1])
            data = {"hwnd": 77}
        elif operation in {"plan_revalidate", "plan_inventory", "plan_before_save", "plan_preview"}:
            assert rows == args[1].actions[:len(rows)]
            data = {"verified_prefix_count": len(rows), "remaining_actions": []}
        elif operation == "plan_save":
            assert kwargs["category"] == "persistence"
            data = {"draft_status_verified": True, "persistence_verified": False}
        elif operation == "verify_saved_draft":
            data = {"visible_persistence_verified": True, "hwnd": 78}
        else:
            raise AssertionError(operation)
        return {"ok": True, "data": data}

    monkeypatch.setattr(server.worker, "call", call)
    monkeypatch.setattr(server.pad_orchestrator, "tasks", AuthoringTasks())
    return rows, calls


def test_protocol_scripted_continuation_and_persistence(monkeypatch):
    rows, calls = fake_native(monkeypatch)

    async def run():
        async with create_connected_server_and_client_session(server.mcp) as client:
            tools = await client.list_tools()
            assert "pad_continue_authoring_task" in {tool.name for tool in tools.tools}

            async def invoke(name, arguments):
                result = await client.call_tool(name, arguments)
                assert not result.isError
                return result.structuredContent or json.loads(result.content[0].text)

            first = await invoke("pad_prepare_authoring_task", {"spec": spec(verify_persistence=True).model_dump()})
            task_id = first["task_id"]
            assert not calls
            refused = await invoke("pad_continue_authoring_task", {"task_id": task_id})
            assert refused["error"]["code"] == "CONFIRM_REQUIRED" and not calls
            partial = await invoke("pad_continue_authoring_task", {
                "task_id": task_id, "confirm": True, "max_actions": 1})
            assert partial["status"] == "paused" and len(rows) == 1
            assert "plan_save" not in calls
            done = await invoke("pad_continue_authoring_task", {"task_id": task_id, "confirm": True})
            assert done["status"] == "completed" and done["hwnd"] == 78
            assert done["verification"]["visible_persistence_verified"] and not done["executed"]
            assert done["progress"]["verified_actions"] == 2
            before = list(calls)
            await invoke("pad_continue_authoring_task", {"task_id": task_id, "confirm": True})
            await invoke("pad_get_authoring_task", {"task_id": task_id})
            assert calls == before and calls.count("plan_create") == 1 and len(rows) == 2

    asyncio.run(run())


def test_uncertain_mutation_is_never_replayed_and_reserves_target():
    async def run():
        tasks = AuthoringTasks()
        plan = spec()
        task_id = tasks.create(plan, "session")["task_id"]
        attempts = []

        async def execute(plan, hwnd, progress):
            attempts.append(1)
            progress(77, 1)
            return {"ok": False, "error": {"code": "TIMEOUT"}}

        result = await tasks.advance(task_id, "session", execute, True)
        assert result["status"] == "recovery_required"
        await tasks.advance(task_id, "session", execute, True)
        assert len(attempts) == 1 and result["progress"]["verified_actions"] == 1
        assert tasks.create(plan, "session")["task_id"] == task_id
        changed = plan.model_copy(deep=True)
        changed.actions[0].parameters["seconds"] = "3"
        assert tasks.create(changed, "session")["error"]["code"] == "TARGET_RESERVED"
        assert (await tasks.advance(task_id, "different", execute, True))["error"]["code"] == "SESSION_CHANGED"
    asyncio.run(run())


def test_concurrent_advances_do_not_duplicate_effects():
    async def run():
        tasks = AuthoringTasks()
        task_id = tasks.create(spec(), "session")["task_id"]
        calls = []

        async def execute(plan, hwnd, progress):
            await asyncio.sleep(0)
            calls.append(1)
            progress(77, 2)
            return {"ok": True, "authored": True}

        await asyncio.gather(*(tasks.advance(task_id, "session", execute, True) for _ in range(3)))
        assert len(calls) == 1
    asyncio.run(run())


def test_cancelled_task_is_not_replayed():
    async def run():
        tasks = AuthoringTasks()
        task_id = tasks.create(spec(), "session")["task_id"]

        async def execute(*args):
            raise asyncio.CancelledError()

        with pytest.raises(asyncio.CancelledError):
            await tasks.advance(task_id, "session", execute, True)
        assert tasks.view(task_id)["status"] == "recovery_required"
    asyncio.run(run())


def test_bounded_retention_preserves_uncertain_tasks():
    tasks = AuthoringTasks(capacity=1)
    tasks.create(spec(), "session")
    different = spec().model_copy(update={"name": "MCP_Test_Other"})
    assert tasks.create(different, "session")["error"]["code"] == "TASK_CAPACITY"


def test_worker_persistence_category_and_quarantine(monkeypatch):
    async def run():
        worker = Worker(SimpleNamespace(operation_timeout_seconds=.01, persistence_timeout_seconds=.5), Mock())
        worker._native = lambda fn, args: fn(*args)
        import time
        try:
            assert (await worker.call("plan_save", time.sleep, .04))["ok"]
            assert (await worker.call("custom_save", time.sleep, .04, category="persistence"))["ok"]
            result = await worker.call("mutation", time.sleep, .04)
            assert result["error"]["code"] == "TIMEOUT" and worker.quarantined
            assert (await worker.call("read", str, "private"))["error"]["code"] == "QUARANTINED"
            assert worker.timings["calls"] == 3
            assert "private" not in str(worker.log.mock_calls)
        finally:
            worker.pool.shutdown(wait=True)
    asyncio.run(run())


def test_adapter_pagination(monkeypatch):
    async def installed(*args):
        return {"ok": True, "data": {"process_candidates": []}}
    monkeypatch.setattr(server.worker, "call", installed)
    async def run():
        first = await server.pad_list_authoring_actions(offset=0, limit=7)
        second = await server.pad_list_authoring_actions(offset=7, limit=7)
        assert len(first["actions"]) == len(second["actions"]) == 7
        assert first["total"] == len(server.ADAPTERS)
        assert not {a["name"] for a in first["actions"]} & {a["name"] for a in second["actions"]}
        assert first["next_offset"] == 7
        assert not (await server.pad_list_authoring_actions(offset=-1))["ok"]
        assert (await server.pad_list_authoring_actions(offset=10000))["actions"] == []
    asyncio.run(run())


def test_variable_references_normalize_case_and_validate_index_variables():
    from pad_mcp.knowledge import KnowledgeBase
    from pad_mcp.semantic import validate
    from pad_mcp.models import PadError
    kb = KnowledgeBase()
    first = {"action": "Set variable", "parameters": {"variable": "Record", "value": "text"}}
    second = {"action": "Set variable", "parameters": {"variable": "Copy", "value": "%RECORD%"}}
    assert validate(kb, [first, second])["ok"]
    second["parameters"]["value"] = "%Record[MissingIndex]%"
    with pytest.raises(PadError, match="before assignment"):
        validate(kb, [first, second])


def test_registered_adapter_is_not_promoted_to_native_verification():
    from pad_mcp.action_resolver import _execution_status
    from pad_mcp.authoring import ADAPTERS
    assert _execution_status({"display_name": "Launch Excel",
        "pad_automation_id": ADAPTERS["Launch Excel"][1]}) == "not_verified_for_execution"
    assert _execution_status({"display_name": "Wait",
        "pad_automation_id": ADAPTERS["Wait"][1]}) == "verified_semantic_adapter"

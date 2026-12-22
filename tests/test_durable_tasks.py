import asyncio
import sys
import pytest
import server
from pad_intelligence.orchestrator.tasks import AuthoringTasks
from pad_intelligence.orchestrator.task_store import ProtectedTaskStore
from pad_mcp.authoring import FlowSpec, TITLE
from pad_mcp.models import PadError


def plan():
    return FlowSpec(name="MCP_Test_Durable", actions=[
        {"action": "Wait", "parameters": {"seconds": str(i)}} for i in (1, 2)])


@pytest.fixture
def store(tmp_path):
    if sys.platform == "win32":
        return ProtectedTaskStore(tmp_path)
    return ProtectedTaskStore(tmp_path, seal=lambda b: b[::-1], unseal=lambda b: b[::-1])


def test_restart_protocol_path(store, monkeypatch):
    rows, calls = [], []
    meta = dict(hwnd=77, pid=123, process_created=12.5, pad_version="v", title=TITLE + plan().name)
    author = server.author
    for attr in ("created", "drafts", "restored", "native_drafts"):
        monkeypatch.setattr(author, attr, {})
    monkeypatch.setattr(author, "_designer", lambda *a: (None, meta, plan().name))
    monkeypatch.setattr(author, "_dialog", lambda *a: None)
    monkeypatch.setattr(author, "_snapshot", lambda *a: dict(actions=list(rows), action_count=len(rows),
                        complete_single_subflow=True, error_count=0))

    async def call(op, fn, *args, **kwargs):
        calls.append(op)
        if op == "plan_create":
            author.created[77] = (12.5, [], [])
            data = {"hwnd": 77}
        elif op == "plan_add":
            rows.append({"action": "Wait", "visible_details": [args[1].parameters["seconds"]]})
            author.drafts[77] = (12.5, list(rows), [a.model_dump() for a in plan().actions[:len(rows)]])
            data = {"hwnd": 77}
        elif op == "plan_save":
            data = {"draft_status_verified": True}
        else:
            try:
                data = fn(*args)
            except PadError as exc:
                return {"ok": False, "error": {"code": exc.code, "message": exc.message}}
        return {"ok": True, "data": data}

    monkeypatch.setattr(server.worker, "call", call)
    monkeypatch.setattr(server.worker, "session", "first")
    monkeypatch.setattr(server.pad_orchestrator, "tasks", AuthoringTasks(store=store))

    async def run():
        key = (await server.pad_prepare_authoring_task(plan(), durable=True))["task_id"]
        assert (await server.pad_continue_authoring_task(key, True, 1))["status"] == "paused"
        assert b"MCP_Test_Durable" not in store._path(key).read_bytes()
        author.created.clear()
        author.drafts.clear()
        server.worker.session = "next"
        server.pad_orchestrator.tasks = AuthoringTasks(store=store)
        assert (await server.pad_list_authoring_tasks())["tasks"][0]["requires_reconciliation"]
        assert not (await server.pad_continue_authoring_task(key, True))["ok"]
        assert not (await server.pad_reconcile_authoring_task(key))["ok"]
        meta["pid"] += 1
        assert not (await server.pad_reconcile_authoring_task(key, True))["ok"]
        meta["pid"] -= 1
        assert (await server.pad_reconcile_authoring_task(key, True))["status"] == "paused"
        assert not author.created and not author.restored
        assert (await server.pad_continue_authoring_task(key, True))["status"] == "completed"
        assert calls.count("plan_create") == calls.count("plan_save") == 1
        assert calls.count("plan_add") == 2
        assert AuthoringTasks(store=store).view(key)["verification"]["draft_status_verified"]
    asyncio.run(run())


def test_crash_and_conflict(store):
    tasks = AuthoringTasks(store=store)
    key = tasks.create(plan(), "a", durable=True)["task_id"]
    stale = AuthoringTasks(store=store)
    stale.load(key)
    tasks.before_mutation(key, "create", None, 0)
    with pytest.raises(PadError, match="another server"):
        stale.persist(stale.records[key])
    fresh = AuthoringTasks(store=store)
    assert fresh.view(key)["pending_mutation"]["operation"] == "create"
    assert fresh.view(key)["status"] == "recovery_required"
    store._path(key).write_bytes(b"corrupt")
    assert AuthoringTasks(store=store).view(key)["error"]["code"] == "TASK_CHECKPOINT_UNREADABLE"


def test_storage_failure_prevents_write(store):
    tasks = AuthoringTasks(store=store)
    key = tasks.create(plan(), "a", durable=True)["task_id"]
    store.seal = lambda data: 1 / 0

    async def forbidden(*args):
        pytest.fail("native operation after checkpoint failure")

    result = asyncio.run(tasks.advance(key, "a", forbidden, True))
    assert result["error"]["code"] == "TASK_CHECKPOINT_FAILED"
    assert store.read(key)["task"]["status"] == "ready"


def test_only_completed_checkpoints_can_expire(store):
    store.capacity = 1
    tasks = AuthoringTasks(store=store)
    key = tasks.create(plan(), "a", durable=True)["task_id"]
    other = plan().model_copy(update={"name": "MCP_Test_Second"})
    assert tasks.create(other, "a", durable=True)["error"]["code"] == "TASK_CAPACITY"
    task = tasks.records[key]
    task.status = "completed"
    task.verified_actions = 2
    tasks.persist(task)
    second = tasks.create(other, "a", durable=True)
    assert store.ids() == [second["task_id"]]

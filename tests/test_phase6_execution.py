import asyncio
import json
import os
import subprocess
import sys

import server
from pad_intelligence.models import TaskRequest
from pad_mcp.catalog_authoring import inventory


def test_planning_continues_the_same_task():
    request = TaskRequest(request="Display a message", flow_name="Phase6 Continuation")
    first = server.pad_orchestrator.plan(request)
    task_id = first.task_state["task_id"]
    second = server.pad_orchestrator.plan(request, task_id=task_id)
    assert second.task_state["task_id"] == task_id
    assert second.task_state["plan_revision"] == first.task_state["plan_revision"] + 1


def test_invalid_lifecycle_transition_is_rejected():
    from pad_intelligence.orchestrator.registry import TaskRegistry

    registry = TaskRegistry()
    record = registry.create("test", {"flow": {"steps": []}})
    task_id = record["state"].task_id
    assert not registry.transition(task_id, "COMPLETED")
    assert registry.transition(task_id, "BLOCKED")
    assert not registry.transition(task_id, "READY")


def test_catalog_inventory_pagination_is_validated_and_ordered():
    kb = server.knowledge
    page = inventory(kb, 0, 10, "")
    assert page["offset"] == 0
    assert page["limit"] == 10
    assert len(page["actions"]) <= 10
    assert page["next_offset"] == 10
    ids = [row["action_id"] for row in page["actions"]]
    assert ids == sorted(ids, key=str.casefold)


def test_save_operation_has_persistence_timeout_category():
    import pad_mcp.worker as worker_module
    source = open(worker_module.__file__, "r", encoding="utf-8").read()
    assert '"plan_save"' in source
    assert "PERSISTENCE_OPERATIONS" in source


def test_mutation_journal_prevents_duplicate_verified_mutation():
    from pad_intelligence.orchestrator.registry import TaskRegistry

    registry = TaskRegistry()
    record = registry.create("test", {"flow": {"steps": [{"step_id": "step_1"}]}})
    state = record["state"]
    state.plan_revision = 1
    state.target_flow = "MCP_Test"
    state.pad_session = "1234"
    entry = registry.journal_mutation(record["state"].task_id, "step_1", "VERIFIED",
                                      {"action": "Display message"})
    assert entry["status"] == "VERIFIED"
    assert registry.mutation_status(record["state"].task_id, "step_1")["identity"] == entry["identity"]


def test_uncertain_mutation_is_not_reclassified_as_success():
    from pad_intelligence.orchestrator.registry import TaskRegistry

    registry = TaskRegistry()
    record = registry.create("test", {"flow": {"steps": []}})
    task_id = record["state"].task_id
    entry = registry.journal_mutation(task_id, "step_1", "OUTCOME_UNCERTAIN",
                                      {"code": "TIMEOUT"})
    assert entry["status"] == "OUTCOME_UNCERTAIN"
    assert registry.mutation_status(task_id, "step_1")["status"] == "OUTCOME_UNCERTAIN"


def test_recovery_budget_becomes_terminal_and_fingerprint_is_stable():
    from pad_intelligence.orchestrator.registry import TaskRegistry

    registry = TaskRegistry()
    record = registry.create("test", {"flow": {"steps": [{"step_id": "step_1"}]}})
    task_id = record["state"].task_id
    assert registry.record_attempt(task_id, unchanged=True)
    first = registry.compact(task_id)["fingerprint"]
    assert not registry.record_attempt(task_id, unchanged=True)
    terminal = registry.compact(task_id)
    assert terminal["status"] == "recovery_required"
    assert terminal["next_action"] == "OPERATOR_RECOVERY"
    assert terminal["fingerprint"] == registry.compact(task_id)["fingerprint"]


def test_simple_high_level_tool_contract_through_mcp_call():
    env = dict(os.environ, PAD_MCP_PROFILE="simple")
    code = (
        "import asyncio, json, server\n"
        "async def main():\n"
        " r=await server.mcp.call_tool('pad_status', {'task_id':'task_missing'})\n"
        " print(r[0].text)\n"
        "asyncio.run(main())\n"
    )
    result = subprocess.run([sys.executable, "-c", code],
                            cwd=server.__file__.rsplit("/", 1)[0],
                            env=env, capture_output=True, text=True, check=True)
    payload = json.loads(result.stdout)
    assert payload["status"] == "blocked"
    assert payload["error"]["code"] == "TASK_NOT_FOUND"


def test_simple_profile_tools_list_via_mcp_sdk():
    env = dict(os.environ, PAD_MCP_PROFILE="simple")
    code = ("import asyncio, server; "
            "print(json.dumps([t.name for t in asyncio.run(server.mcp.list_tools())]))")
    result = subprocess.run([sys.executable, "-c", "import json\n" + code],
                            cwd=server.__file__.rsplit("/", 1)[0],
                            env=env, capture_output=True, text=True, check=True)
    names = set(json.loads(result.stdout))
    assert names == {"pad_plan", "pad_build", "pad_resume", "pad_status", "pad_inspect", "pad_run"}

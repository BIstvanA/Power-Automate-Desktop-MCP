from pad_intelligence.models import TaskRequest
from pad_intelligence.orchestrator.agent import PADOrchestrator


class FakeDiscovery:
    def __init__(self):
        self.calls = []

    def discover(self, request, *, pad_version=None, limit=20):
        self.calls.append((request, pad_version, limit))
        return {
            "ok": True,
            "coverage": {"complete": True},
            "candidate_count": 1,
            "candidates": [{
                "action_id": "action-1",
                "automation_id": "SetVariable",
                "display_name": "Set variable",
                "category": "Variables",
                "match_reason": ["action name: variable"],
                "schema_status": "documented",
                "execution_status": "verified_semantic_adapter",
                "limitations": [],
            }],
        }


def test_orchestrator_routes_request_through_discovery_and_returns_plan():
    discovery = FakeDiscovery()
    orchestrator = PADOrchestrator(discovery=discovery)
    plan = orchestrator.plan(
        TaskRequest(request="set a variable", flow_name="Intelligence_Test"),
        candidate_limit=7,
    )

    assert discovery.calls == [("set a variable", None, 7)]
    assert plan.flow.name == "Intelligence_Test"
    assert plan.flow.steps[0].display_name == "Set variable"
    assert plan.discovery[0]["action_id"] == "action-1"
    assert plan.blockers == []



def test_orchestrator_keeps_unverified_catalogue_steps_progressive():
    discovery = FakeDiscovery()
    orchestrator = PADOrchestrator(discovery=discovery)
    plan = orchestrator.plan(TaskRequest(request="set a variable"))
    result = orchestrator.builder.plan_authoring(plan.flow)
    assert result["steps"][0]["strategy"] == "discovered_native"
    assert result["steps"][0]["authorable_as_draft"]
    assert plan.blockers == []



def test_orchestrator_discovers_each_requested_operation_independently():
    class PerOperationDiscovery:
        def __init__(self):
            self.calls = []
        def discover(self, request, *, pad_version=None, limit=20):
            self.calls.append(request)
            table = {
                "Create folder": ("a-create", "Files.CreateFolder", "Create folder", "Files"),
                "Get files in folder": ("a-list", "Folder.GetFiles", "Get files in folder", "Folder"),
                "Move file": ("a-move", "Files.MoveFile", "Move file", "Files"),
            }
            action_id, automation_id, display_name, category = table[request]
            return {"ok": True, "candidates": [{
                "action_id": action_id, "automation_id": automation_id,
                "display_name": display_name, "category": category,
                "match_reason": ["exact operation query"], "schema_status": "partial",
                "limitations": [],
            }]}
    discovery = PerOperationDiscovery()
    plan = PADOrchestrator(discovery=discovery).plan(TaskRequest(
        request="Create a folder, get all CSV files from a source folder, and move them into the new folder"
    ))
    assert discovery.calls == ["Create folder", "Get files in folder", "Move file"]
    assert [step.step_id for step in plan.flow.steps] == [
        "create_folder", "list_files", "iterate_files", "move_files"
    ]
    assert plan.readiness == "plan_incomplete"
    assert plan.flow.steps[2].structural_kind == "loop"
    assert plan.skill_lifecycle and all(item["invoked"] for item in plan.skill_lifecycle)

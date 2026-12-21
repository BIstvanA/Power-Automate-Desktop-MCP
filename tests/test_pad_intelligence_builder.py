import pytest

from pad_intelligence.agents.builder import BuilderAgent
from pad_intelligence.models import FlowSpec, FlowStep, ParameterValue
from pad_intelligence.agents.architect import FlowArchitectAgent


def step(**overrides):
    values = dict(
        step_id="step_1", purpose="Capture the current date and time",
        action_id="kb-date-time", automation_id="DateTime.GetCurrentDateTime",
        display_name="Get current date and time", schema_status="documented",
        execution_status="untrusted_metadata_label",
    )
    values.update(overrides)
    return FlowStep(**values)


def flow(*steps):
    return FlowSpec(name="Intelligence_Draft", objective="Test progressive authoring", steps=list(steps))


def test_builder_converts_semantic_adapter_without_trusting_execution_status():
    native = BuilderAgent().to_native_spec(flow(step()))
    assert native.actions[0].action == "Get current date and time"


def test_builder_routes_exact_catalogue_identity_to_discovered_native():
    item = step(action_id="kb-move-file", automation_id="Files.MoveFile",
                display_name="Move file", category="Files",
                schema_status="unverified", execution_status="not_verified_for_execution")
    result = BuilderAgent().resolve_step(item)
    assert result["strategy"] == "discovered_native"
    assert result["authorable_as_draft"] is True


def test_builder_preserves_incomplete_adapter_as_draft():
    item = step(action_id="kb-set", automation_id="LanguageConstructs.Assign",
                display_name="Set variable")
    result = BuilderAgent().resolve_step(item)
    assert result["strategy"] == "draft_pending_inspection"
    assert "variable" in result["missing_information"]
    assert result["authorable_as_draft"] is True


def test_builder_preserves_supplied_values_and_warns_about_missing_parameters():
    item = step(action_id="kb-set", automation_id="LanguageConstructs.Assign",
                display_name="Set variable", parameters={
                    "variable": ParameterValue(value="Target", source="user")
                })
    result = BuilderAgent().resolve_step(item)
    assert result["parameters"]["variable"] == "Target"
    assert "value" in result["missing_information"]


def test_builder_does_not_use_similar_name_for_identity_mismatch():
    item = step(automation_id="Other.AutomationId", category="Variables")
    assert BuilderAgent().resolve_step(item)["strategy"] == "discovered_native"


def test_builder_marks_unresolvable_identity_as_unsupported_without_dropping_step():
    item = step(action_id="unresolved", automation_id="", category=None)
    result = BuilderAgent().resolve_step(item)
    assert result["strategy"] == "unsupported"
    assert result["step_id"] == "step_1"


def test_to_native_spec_refuses_mixed_or_incomplete_plan_without_losing_plan():
    item = step(action_id="kb-move", automation_id="Files.MoveFile",
                display_name="Move file", category="Files")
    with pytest.raises(ValueError, match="progressive per-step"):
        BuilderAgent().to_native_spec(flow(item))


def test_architect_builds_ordered_multi_step_file_workflow():
    candidates = [
        {"action_id":"a-create","automation_id":"Files.CreateFolder","display_name":"Create folder","category":"Files"},
        {"action_id":"a-list","automation_id":"Folder.GetFiles","display_name":"Get files in folder","category":"Folder"},
        {"action_id":"a-loop","automation_id":"FlowControl.ForEach","display_name":"For each","category":"FlowControl"},
        {"action_id":"a-move","automation_id":"Files.MoveFile","display_name":"Move file","category":"Files"},
    ]
    planned = FlowArchitectAgent().draft(
        type("Task", (), {"request":"Create a folder, get all CSV files from a source folder, and move them into the new folder.",
                          "flow_name":None,"execution_requested":False})(),
        {"ok":True,"candidates":candidates},
    )
    assert [s.step_id for s in planned.steps] == [
        "create_folder", "list_files", "iterate_files", "move_files"
    ]
    assert planned.steps[2].structural_kind == "loop"
    assert planned.steps[2].depends_on == ["list_files"]
    assert planned.steps[3].depends_on == ["iterate_files", "create_folder"]
    assert planned.steps[0].expected_outputs == ["DestinationFolder"]


def test_semantic_adapter_without_kb_action_identity_stays_pending():
    item = step(action_id="", display_name="Set variable",
                automation_id="LanguageConstructs.Assign")
    result = BuilderAgent().resolve_step(item)
    assert result["strategy"] == "draft_pending_inspection"
    assert result["missing_information"]


def test_architect_keeps_missing_recipe_operations_as_notes():
    candidates = [
        {"action_id":"a-create","automation_id":"Files.CreateFolder","display_name":"Create folder","category":"Files"},
        {"action_id":"a-list","automation_id":"Folder.GetFiles","display_name":"Get files in folder","category":"Folder"},
        {"action_id":"a-move","automation_id":"Files.MoveFile","display_name":"Move file","category":"Files"},
    ]
    planned = FlowArchitectAgent().draft(
        type("Task", (), {"request":"Create a folder, get all CSV files from a source folder, and move them into the new folder.",
                          "flow_name":None,"execution_requested":False})(),
        {"ok":True,"candidates":candidates},
    )
    assert [s.step_id for s in planned.steps] == [
        "create_folder", "list_files", "iterate_files", "move_files"
    ]
    assert planned.steps[2].structural_kind == "loop"
    assert planned.steps[2].lifecycle.value == "unresolved"
    assert any("structural blocks" in note.lower() for note in planned.notes)


def test_builder_preserves_dependencies_and_refuses_flattening():
    first = step(step_id="first")
    second = step(step_id="second", depends_on=["first"])
    with pytest.raises(ValueError, match="dependencies"):
        BuilderAgent().to_native_spec(flow(first, second))



def test_discovered_native_strategy_preserves_parameter_provenance():
    item = step(action_id="kb-move", automation_id="Files.MoveFile",
                display_name="Move file", category="Files",
                parameters={"source_path": ParameterValue(value="C:/a.csv", source="user")})
    result = BuilderAgent().resolve_step(item)
    assert result["strategy"] == "discovered_native"
    assert result["parameters"]["source_path"] == "C:/a.csv"
    assert result["parameter_provenance"]["source_path"]["source"] == "user"

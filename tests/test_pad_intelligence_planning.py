import pytest
from pydantic import ValidationError

from pad_intelligence.agents.architect import FlowArchitectAgent
from pad_intelligence.models import FlowSpec, FlowStep, RequestedOperation, RiskLevel, TaskRequest


def test_list_files_does_not_become_move_files():
    operations = FlowArchitectAgent().decompose(TaskRequest(request="List all CSV files in the source folder"))
    assert [item.operation_id for item in operations] == ["list_files"]
    assert operations[0].action_semantics == "Get files in folder"


def test_copy_files_does_not_become_move_files():
    operations = FlowArchitectAgent().decompose(TaskRequest(request="Copy all files from the source folder"))
    assert [item.operation_id for item in operations] == ["copy_files"]
    assert operations[0].risk_class == RiskLevel.NORMAL


def test_delete_files_is_explicitly_high_risk():
    operations = FlowArchitectAgent().decompose(TaskRequest(request="Delete all files from the folder"))
    assert [item.operation_id for item in operations] == ["delete_files"]
    assert operations[0].risk_class == RiskLevel.HIGH


def test_folder_word_alone_does_not_infer_a_move():
    operations = FlowArchitectAgent().decompose(TaskRequest(request="Create a folder for monthly reports"))
    assert [item.operation_id for item in operations] == ["create_folder"]


def test_bulk_move_keeps_loop_as_unresolved_structural_operation():
    operations = FlowArchitectAgent().decompose(TaskRequest(
        request="Get all CSV files from the source folder and move them into the destination folder"
    ))
    ids = [item.operation_id for item in operations]
    assert ids == ["list_files", "iterate_files", "move_files"]
    assert operations[1].structural_kind == "loop"
    assert operations[1].depends_on == ["list_files"]
    assert operations[2].depends_on == ["iterate_files"]


def test_create_list_move_builds_logical_dependencies_before_ordering():
    operations = FlowArchitectAgent().decompose(TaskRequest(
        request="Create a folder, get all CSV files from a source folder, and move them into the new folder"
    ))
    ids = [item.operation_id for item in operations]
    assert ids == ["create_folder", "list_files", "iterate_files", "move_files"]
    assert operations[-1].depends_on == ["iterate_files", "create_folder"]


def test_missing_candidate_preserves_requested_operation():
    task = TaskRequest(request="List all files in folder")
    operations = FlowArchitectAgent().decompose(task)
    flow = FlowArchitectAgent().draft(task, {
        "operations": operations,
        "by_operation": {"list_files": {"ok": True, "candidates": []}},
    })
    assert len(flow.steps) == 1
    assert flow.steps[0].step_id == "list_files"
    assert flow.steps[0].action_id is None
    assert flow.steps[0].lifecycle.value == "unresolved"


def test_ambiguous_folder_operation_requests_clarification():
    operations = FlowArchitectAgent().decompose(TaskRequest(request="Handle files in the archive folder"))
    assert operations[0].operation_id == "clarify_file_operation"
    assert operations[0].unresolved_information


def test_structured_operations_are_preserved():
    requested = RequestedOperation(
        operation_id="read_csv", purpose="Read the CSV file",
        action_semantics="Read text from file", inputs={"path": "C:/data/a.csv"},
        expected_outputs=["CsvText"], required_capabilities=["file_system"],
    )
    task = TaskRequest(request="Process a CSV", operations=[requested])
    assert FlowArchitectAgent().decompose(task)[0] == requested


def test_workflow_graph_rejects_duplicate_ids():
    with pytest.raises(ValidationError, match="unique"):
        FlowSpec(name="x", objective="x", steps=[
            FlowStep(step_id="same", purpose="a"),
            FlowStep(step_id="same", purpose="b"),
        ])


def test_workflow_graph_rejects_forward_dependencies_and_cycles():
    with pytest.raises(ValidationError, match="must appear before"):
        FlowSpec(name="x", objective="x", steps=[
            FlowStep(step_id="a", purpose="a", depends_on=["b"]),
            FlowStep(step_id="b", purpose="b"),
        ])



def test_structured_input_values_and_provenance_survive_planning():
    operation = RequestedOperation(
        operation_id="read_file", purpose="Read the input file",
        action_semantics="Read text from file",
        inputs={"path": "C:/data/source.csv", "encoding": {"value": "utf-8", "source": "user"}},
    )
    task = TaskRequest(request="Read the source file", operations=[operation])
    flow = FlowArchitectAgent().draft(task, {
        "operations": [operation],
        "by_operation": {"read_file": {"ok": True, "candidates": [{
            "action_id": "read-1", "automation_id": "Files.ReadText",
            "display_name": "Read text from file", "category": "Files",
            "schema_status": "partial", "match_reason": [], "limitations": [],
        }]}},
    })
    params = flow.steps[0].parameters
    assert params["path"].value == "C:/data/source.csv"
    assert params["path"].source == "structured_operation_input"
    assert params["encoding"].value == "utf-8"
    assert params["encoding"].source == "user"

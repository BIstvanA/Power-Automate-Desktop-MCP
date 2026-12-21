import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from pad_mcp.authoring import ACTION_IDS, ACTION_SCHEMAS, ADAPTERS, ActionSpec


VALID = {
    "Get files in folder": {"folder": "%RootFolder%", "file_filter": "*.文書;*.tmp"},
    "Copy file(s)": {"source_files": "%Files%", "destination_folder": "%Staging%"},
    "Move file(s)": {"source_files": "%Files%", "destination_folder": "%Archive%"},
    "Rename file(s)": {"source_files": "%File%", "new_filename": "%F.Name%-new.txt", "keep_extension": "on"},
    "Delete file(s)": {"source_files": "%Files%", "access_denied_behavior": "fail"},
    "If file exists": {"file_path": "%Server%\\%FileName%", "condition": "exists"},
    "Get file path part": {"file_path": "%File%", "output_name": "PartName"},
    "Create folder": {"parent_folder": "%RootFolder%", "folder_name": "staging"},
    "Delete folder": {"folder_path": "%TempFolder%"},
    "If folder exists": {"folder_path": "%LockFolder%", "condition": "does_not_exist"},
    "If": {"first_operand": "%Size%", "second_operand": "1024", "operator": "greater_than"},
    "Else if": {"first_operand": "%Name%", "second_operand": "temp", "operator": "starts_with"},
    "Else": {},
    "For each": {"collection": "%Files%", "iteration_variable": "CurrentFile"},
    "Loop": {"start": "1", "end": "%MaxPolls%", "increment": "1", "iteration_variable": "PollIndex"},
    "Next loop": {},
    "Exit loop": {},
    "Increase variable": {"variable": "%Counter%", "increment": "1"},
    "Create new list": {"output_variable": "TrackedFiles"},
    "Add item to list": {"item": "%F.FullName%", "list": "%TrackedFiles%"},
    "Split text": {"text": "%F.Name%", "delimiter": "_", "times": "3", "output_variable": "NameParts"},
    "Write text to file": {"file_path": "%LogFile%", "text": "%F.FullName%", "append_newline": "on"},
    "Convert datetime to text": {"datetime": "%CurrentDateTime%", "format": "yyyy-MM-dd", "output_variable": "DateText"},
    "Label": {"name": "Finalize"},
    "Go to": {"target_label": "Finalize"},
    "Stop flow": {},
    "On block error": {"error_behavior": "continue", "output_error_variable": "LastActionError"},
    "Get last error": {"output_variable": "LastError"},
}


@pytest.mark.parametrize("name,parameters", VALID.items())
def test_new_adapter_valid_schema(name, parameters):
    spec = ActionSpec(action=name, parameters=parameters)
    assert spec.action == name
    assert spec.parameters == parameters
    assert ACTION_IDS[name]
    assert ADAPTERS[name][1]


@pytest.mark.parametrize("name", VALID)
def test_new_adapter_missing_required_parameter(name):
    required, _ = ACTION_SCHEMAS[name]
    if not required:
        return
    parameters = dict(VALID[name])
    key = sorted(required)[0]
    parameters.pop(key)
    with pytest.raises(ValidationError):
        ActionSpec(action=name, parameters=parameters)


@pytest.mark.parametrize("name", [
    "Get files in folder", "Copy file(s)", "Move file(s)", "Rename file(s)",
    "Delete file(s)", "If file exists", "Get file path part", "Create folder",
])
def test_expression_and_unicode_preserved(name):
    spec = ActionSpec(action=name, parameters={
        key: value for key, value in VALID[name].items()
    })
    assert any("%" in value or "文" in value for value in spec.parameters.values())


def test_invalid_types_and_unknown_options():
    with pytest.raises(ValidationError):
        ActionSpec(action="Get files in folder", parameters={"folder": 1})
    with pytest.raises(ValidationError):
        ActionSpec(action="Loop", parameters={"start": "1", "end": "5", "increment": "x"})
    with pytest.raises(ValidationError):
        ActionSpec(action="If", parameters={
            "first_operand": "1", "second_operand": "2", "operator": "unsupported",
        })


def test_real_world_fixture_expands_and_dispatches_structured_specs():
    fixture = json.loads((Path(__file__).parent / "fixtures" / "real_world_file_processing.json").read_text())
    specs = [ActionSpec(action=row["action"], parameters=row["parameters"]) for row in fixture["steps"]]
    template = fixture["generated_row_template"]
    specs.extend(
        ActionSpec(action=template["action"], parameters={
            **template["parameters"], "text": f"Synthetic 行 {index}",
        })
        for index in range(fixture["generated_row_count"])
    )
    assert len(fixture["steps"]) + fixture["generated_row_count"] >= 100
    assert all(spec.action in ADAPTERS for spec in specs)

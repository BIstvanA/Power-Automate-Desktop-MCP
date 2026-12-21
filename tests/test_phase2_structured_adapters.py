import pytest
import json
from pathlib import Path
from pydantic import ValidationError

from pad_mcp.authoring import ACTION_IDS, ACTION_SCHEMAS, ADAPTERS, ActionSpec, PHASE2_ACTION_NAMES


PHASE2_VALID = {
    "Launch Excel": {"launch_mode": "launch_new", "visible": "true", "instance_variable": "ExcelInstance"},
    "Read from Excel worksheet": {"excel_instance": "%ExcelInstance%", "start_column": "A", "start_row": "1", "read_mode": "range", "end_column": "D", "end_row": "%FirstFreeRow%", "output_variable": "ExcelData"},
    "Write to Excel worksheet": {"excel_instance": "%ExcelInstance%", "value": "%ExcelData%", "column": "A", "row": "%FirstFreeRow%", "write_mode": "data_table"},
    "Save Excel": {"excel_instance": "%ExcelInstance%", "save_mode": "save"},
    "Close Excel": {"excel_instance": "%ExcelInstance%", "save_or_discard": "save"},
    "Set active Excel worksheet": {"excel_instance": "%ExcelInstance%", "worksheet": "Report"},
    "Get first free column/row from Excel worksheet": {"excel_instance": "%ExcelInstance%", "output_first_free_column": "FirstFreeColumn", "output_first_free_row": "FirstFreeRow"},
    "Get all Excel worksheets": {"excel_instance": "%ExcelInstance%", "output_variable": "Worksheets"},
    "Add new worksheet": {"excel_instance": "%ExcelInstance%", "worksheet_name": "Report"},
    "Get first free row on column from Excel worksheet": {"excel_instance": "%ExcelInstance%", "column": "A", "output_variable": "FirstFreeRow"},
    "Read from CSV file": {"file_path": "%InputFile%", "encoding": "UTF-8", "delimiter": "comma", "header": "true", "output_variable": "CsvData"},
    "Write to CSV file": {"input_data_table": "%CsvData%", "file_path": "C:\\\\Lab\\\\output.csv", "write_mode": "overwrite", "encoding": "UTF-8"},
    "Read text from file": {"file_path": "\\\\server\\share\\măsurare.txt", "encoding": "UTF-8", "read_mode": "entire_file", "output_variable": "LogText"},
    "Create new data table": {"column_definitions": "[['Name','Text'],['Amount','Number']]", "initial_rows": "[]", "output_variable": "ReportData"},
    "Insert row into data table": {"data_table": "%ReportData%", "row_values": "%CurrentRow%", "row_position": "%Index%"},
    "Delete row from data table": {"data_table": "%ReportData%", "row_index": "%Index%"},
    "Filter data table": {"data_table": "%ReportData%", "column": "Amount", "operator": "greater_than", "operand": "0", "output_variable": "FilteredData"},
    "Sort data table": {"data_table": "%FilteredData%", "column": "Amount", "sort_direction": "descending", "output_variable": "SortedData"},
    "Replace text": {"text": "%CustomerName%", "search_text": "  ", "replacement_text": " ", "use_regular_expression": "off", "ignore_case": "true", "output_variable": "NormalizedName"},
    "Trim text": {"text": "%CustomerName%", "trim_mode": "both", "output_variable": "TrimmedName"},
    "Change text case": {"text": "%TrimmedName%", "case_mode": "uppercase", "output_variable": "UpperName"},
    "Get subtext": {"text": "%OrderCode%", "start_position": "1", "length": "4", "output_variable": "Prefix"},
    "Parse text": {"text": "A1;42", "search_text": r"\d+", "use_regular_expression": "on", "ignore_case": "off", "output_position": "MatchPosition", "output_matched_text": "MatchedText"},
    "Convert text to number": {"text": "%AmountText%", "output_variable": "Amount"},
    "Convert number to text": {"number": "%Amount%", "decimal_places": "2", "use_thousands_separator": "on", "output_variable": "AmountText"},
    "Add to datetime": {"datetime": "%ReportDate%", "amount": "1", "time_unit": "day", "output_variable": "NextDate"},
    "Subtract dates": {"start_datetime": "%EndDate%", "end_datetime": "%StartDate%", "difference_unit": "day", "output_variable": "AgeDays"},
    "Convert text to datetime": {"text": "2026-12-21", "format_mode": "custom", "custom_format": "yyyy-MM-dd", "output_variable": "ReportDate"},
    "Remove duplicate items from list": {"list": "%Files%", "ignore_case": "true", "output_variable": "UniqueFiles"},
    "Get subfolders in folder": {"parent_folder": "%RootFolder%", "folder_filter": "*", "include_subfolders": "true", "access_denied_behavior": "skip", "output_variable": "Subfolders"},
}


@pytest.mark.parametrize("name,parameters", PHASE2_VALID.items())
def test_phase2_valid_semantic_schema(name, parameters):
    spec = ActionSpec(action=name, parameters=parameters)
    assert spec.action in PHASE2_ACTION_NAMES
    assert spec.parameters == parameters
    assert len(ACTION_IDS[name]) > 0
    assert ADAPTERS[name][1]


@pytest.mark.parametrize("name", PHASE2_VALID)
def test_phase2_required_parameters(name):
    required, _ = ACTION_SCHEMAS[name]
    if not required:
        return
    parameters = dict(PHASE2_VALID[name])
    for key in required:
        invalid = dict(parameters)
        invalid.pop(key)
        with pytest.raises(ValidationError):
            ActionSpec(action=name, parameters=invalid)


def test_phase2_unknown_parameter_and_conditional_fields():
    with pytest.raises(ValidationError):
        ActionSpec(action="Trim text", parameters={"text": "%Text%", "unknown": "value"})
    with pytest.raises(ValidationError):
        ActionSpec(action="Convert text to datetime", parameters={"text": "%Text%", "format_mode": "custom"})
    with pytest.raises(ValidationError):
        ActionSpec(action="Read from CSV file", parameters={"file_path": "%File%", "delimiter": "custom"})
    with pytest.raises(ValidationError):
        ActionSpec(action="Launch Excel", parameters={"launch_mode": "open_existing"})


def test_phase2_expression_and_unicode_preservation():
    spec = ActionSpec(action="Read text from file", parameters={
        "file_path": "\\\\server\\Romanian\\Mălina-árvíztűrő.txt",
        "encoding": "UTF-8",
        "output_variable": "Content",
    })
    assert spec.parameters["file_path"] == "\\\\server\\Romanian\\Mălina-árvíztűrő.txt"


def test_phase2_acceptance_fixtures_are_structured_and_expected():
    fixture_dir = Path(__file__).parent / "fixtures"
    excel = json.loads((fixture_dir / "excel_reporting_phase2.json").read_text(encoding="utf-8"))
    csv = json.loads((fixture_dir / "csv_reconciliation_phase2.json").read_text(encoding="utf-8"))

    excel_specs = [ActionSpec(action=row["action"], parameters=row["parameters"])
                   for row in excel["steps"]]
    excel_specs.extend(ActionSpec(action=excel["generated_row_template"]["action"],
                                  parameters={**excel["generated_row_template"]["parameters"],
                                              "item": f"Synthetic row {index}"})
                       for index in range(excel["generated_row_count"]))
    assert len(excel["steps"]) + excel["generated_row_count"] >= 70
    assert all(spec.action in ADAPTERS for spec in excel_specs)

    csv_specs = [ActionSpec(action=row["action"], parameters=row["parameters"])
                 for row in csv["steps"]]
    assert len(csv_specs) >= 28
    assert all(spec.action in ADAPTERS for spec in csv_specs)
    assert csv["uncertain_commit"]["timeout"] is True
    assert csv["uncertain_commit"]["batch_continuation"] == "stop"

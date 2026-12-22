import pytest
from pydantic import ValidationError

from pad_mcp.authoring import ACTION_IDS, ACTION_SCHEMAS, ADAPTERS, ActionSpec, PHASE3_ACTION_NAMES


PHASE3_VALID = {
    "Append line to text": {"text": "Alpha", "line": "Beta", "output_variable": "CombinedText"},
    "Create HTML content": {"output_variable": "HtmlText"},
    "Create random text": {"minimum_length": "4", "maximum_length": "8", "use_uppercase": "on", "use_digits": "on", "output_variable": "RandomText"},
    "Crop text": {"text": "prefixVALUEsuffix", "end_text": "suffix", "ignore_case": "off", "output_variable": "CroppedText"},
    "Escape text for regular expression": {"text": r"a+b.*", "output_variable": "EscapedText"},
    "Join text": {"list": "%TextList%", "separator": ";", "output_variable": "JoinedText"},
    "Pad text": {"text": "42", "padding_text": "0", "total_length": "6", "output_variable": "PaddedText"},
    "Recognize entities in text": {"text": "Contact Ana in București", "output_variable": "Entities"},
    "Reverse text": {"text": "árvíztűrő", "output_variable": "ReversedText"},
    "Clear data table": {"data_table": "%ReportData%"},
    "Clear list": {"list": "%ProcessedFiles%"},
    "Decrease variable": {"variable": "%Counter%", "decrement": "1"},
    "Filter list": {"list": "%Files%", "ignore_case": "true", "output_variable": "FilteredFiles"},
    "Merge lists": {"first_list": "%Files%", "second_list": "%MoreFiles%", "output_variable": "MergedFiles"},
    "Remove item from list": {"list": "%Files%", "index": "%Index%"},
    "Reverse list": {"list": "%Files%"},
    "Shuffle list": {"list": "%Files%"},
    "Sort list": {"list": "%Files%", "sort_by_properties": "off"},
    "Truncate number": {"number": "%Amount%", "output_variable": "TruncatedAmount"},
    "Convert Base64 to file": {"base64_text": "%Payload%", "file_path": "C:\\MCP_Test\\payload.bin"},
    "Convert binary data to file": {"file_path": "C:\\MCP_Test\\payload.bin"},
    "Convert file to Base64": {"file_path": "\\\\server\\share\\payload.bin", "output_variable": "Base64Payload"},
    "Convert file to binary data": {"file_path": "%PayloadFile%", "output_variable": "BinaryPayload"},
    "Copy folder": {"source_folder": "%SourceFolder%", "destination_folder": "%DestinationFolder%", "output_variable": "CopiedFolder"},
    "Empty folder": {"folder": "%TemporaryFolder%"},
    "Get special folder": {"output_variable": "SpecialFolder"},
    "Rename folder": {"folder": "%SourceFolder%", "new_name": "archive", "output_variable": "RenamedFolder"},
    "Clear clipboard contents": {},
    "Get clipboard text": {"output_variable": "ClipboardText"},
    "Set clipboard text": {"text": "București árvíztűrő"},
}


@pytest.mark.parametrize("name,parameters", PHASE3_VALID.items())
def test_phase3_valid_semantic_schema(name, parameters):
    spec = ActionSpec(action=name, parameters=parameters)
    assert spec.action in PHASE3_ACTION_NAMES
    assert spec.parameters == parameters
    assert ACTION_IDS[name]
    assert ADAPTERS[name][1]


@pytest.mark.parametrize("name", PHASE3_VALID)
def test_phase3_missing_required_parameters(name):
    required, _ = ACTION_SCHEMAS[name]
    if not required:
        return
    parameters = dict(PHASE3_VALID[name])
    for key in required:
        invalid = dict(parameters)
        invalid.pop(key)
        with pytest.raises(ValidationError):
            ActionSpec(action=name, parameters=invalid)


def test_phase3_unknown_parameter_and_expression_preservation():
    with pytest.raises(ValidationError):
        ActionSpec(action="Reverse text", parameters={"text": "%Text%", "unknown": "value"})
    with pytest.raises(ValidationError):
        ActionSpec(action="Create HTML content", parameters={"html_content": "<b>text</b>"})
    with pytest.raises(ValidationError):
        ActionSpec(action="Convert binary data to file", parameters={"binary_data": "%Binary%", "file_path": "C:\\payload.bin"})
    spec = ActionSpec(action="Set clipboard text", parameters={"text": "București \n %Files[Index]% \n árvíztűrő"})
    assert spec.parameters["text"] == "București \n %Files[Index]% \n árvíztűrő"

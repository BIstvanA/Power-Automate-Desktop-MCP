# Read from CSV file

**Status:** partially_documented

**Catalog description:** Read a CSV file into a data table

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| File path | input | EditableTextBox | The CSV file to read. This can be a file path, or a variable containing a file or a textual path | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The contents of the CSV file as a data table | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

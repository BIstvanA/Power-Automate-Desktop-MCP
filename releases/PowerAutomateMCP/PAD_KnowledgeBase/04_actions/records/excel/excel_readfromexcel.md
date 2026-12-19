# Read from Excel worksheet

**Status:** partially_documented

**Catalog description:** Reads the value of a cell, a named cell or a range of cells from the active worksheet of an Excel instance

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Start column | input | EditableTextBox | The cell column (single cell's value) or first column as a numeric value or a letter | Not verified |
| Start row | input | EditableTextBox | The cell row (single cell's value) or first row number | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The value of a single cell | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

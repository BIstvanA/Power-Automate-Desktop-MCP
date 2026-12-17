# Get first free row on column from Excel worksheet

**Status:** partially_documented

**Catalog description:** Retrieve the first free row, given the column of the active worksheet

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Column | input | EditableTextBox | The index or letter that identifies the column. Column numbering starts from index 1 | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The numeric value of the given column's first fully empty row | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

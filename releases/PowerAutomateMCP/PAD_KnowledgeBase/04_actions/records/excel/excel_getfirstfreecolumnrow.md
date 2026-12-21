# Get first free column/row from Excel worksheet

**Status:** partially_documented

**Catalog description:** Retrieves the first free column and/or row of the active worksheet. This is useful for adding new data into a worksheet that already has data in it

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The numeric value of the first fully empty column. For example, if column F is the first empty column, it will be stored as '6' | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The numeric value of the first fully empty row. For example, if row 7 is the first empty row, it will be stored as '7' | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

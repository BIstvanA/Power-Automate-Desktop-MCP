# Find and replace cells in Excel worksheet

**Status:** partially_documented

**Catalog description:** Finds text and replaces it with another in the active worksheet of an Excel instance

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Text to find | input | EditableTextBox | The text to find in the worksheet | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The index of the column found | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The index of the row found | Not verified |

## Boolean options

All matches:; Match case:; Match entire cell contents:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

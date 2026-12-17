# Get screen resolution

**Status:** partially_documented

**Catalog description:** Gets the width, height, bit count and frequency of a selected monitor

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Monitor number | input | EditableTextBox | The number of the monitor to get the resolution of | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The width of the monitor | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The height of the monitor | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The monitor bit count | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The monitor frequency | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

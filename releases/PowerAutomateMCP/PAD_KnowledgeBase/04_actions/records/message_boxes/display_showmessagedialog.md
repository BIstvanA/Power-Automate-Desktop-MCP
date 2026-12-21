# Display message

**Status:** partially_documented

**Catalog description:** Displays a message box

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Message box title | input | EditableTextBox | The text to use as the message box title | Not verified |
| Message to display | input | EditableTextBox | Specify the text to display as the message | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The text of the button pressed | Not verified |

## Boolean options

Keep message box always on top:; Close message box automatically:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

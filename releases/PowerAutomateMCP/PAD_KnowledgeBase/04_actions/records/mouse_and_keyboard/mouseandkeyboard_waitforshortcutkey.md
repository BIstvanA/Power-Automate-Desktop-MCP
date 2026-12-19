# Wait for shortcut key

**Status:** partially_documented

**Catalog description:** Pause the flow run until a specific shortcut key is pressed. Shortcut keys must contain at least one key or a key and one of (ctrl, alt, shift)

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The index of the shortcut key if the shortcut keys are in a list format. | Not verified |

## Boolean options

Continue flow run on timeout:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

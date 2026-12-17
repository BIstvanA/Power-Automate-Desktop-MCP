# Launch Access

**Status:** partially_documented

**Catalog description:** Launches an Access database

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Database path | input | EditableTextBox | The full path of the Access database to open. | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The specific Access instance for use with later Access actions. This allows the user to specify which of the potentially several Access documents to access. | Not verified |

## Boolean options

User interaction mode:; Make instance visible:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

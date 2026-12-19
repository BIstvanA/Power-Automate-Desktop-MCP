# Open CMD session

**Status:** partially_documented

**Catalog description:** Open a new CMD session

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Working folder | input | EditableTextBox | The full path of the folder to start the CMD session, if applicable | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The CMD session for use with later CMD actions | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

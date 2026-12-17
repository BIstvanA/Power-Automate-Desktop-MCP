# List FTP directory

**Status:** partially_documented

**Catalog description:** This action returns the subdirectories and files contained in the current directory of an FTP connection

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Path | input | EditableTextBox | The path that you want to list. | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The listed directories | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The listed files | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

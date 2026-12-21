# Open terminal session

**Status:** partially_documented

**Catalog description:** Open a new terminal session

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Installation path | input | EditableTextBox | The installation path of the provider's application on the user's file system | Not verified |
| Profile | input | EditableTextBox | The file that contains the preconfigured connection | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The specific terminal session for use with later terminal emulation commands | Not verified |

## Boolean options

Attach to running session:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

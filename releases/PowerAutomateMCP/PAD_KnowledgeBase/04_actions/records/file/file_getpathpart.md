# Get file path part

**Status:** partially_documented

**Catalog description:** Retrieve one or more parts (directory, filename, extension, etc.) from a text that represents a file path

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| File path | input | EditableTextBox | The file path to use as the source | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The root path of the source file | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The directory of the source file | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The name of the source file | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The file name (without the extension) of the source file | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The extension (for example, .doc) of the source file | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

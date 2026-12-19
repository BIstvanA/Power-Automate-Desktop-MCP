# Copy file(s)

**Status:** partially_documented

**Catalog description:** Copy one or more files into a destination folder

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| File(s) to copy | input | EditableTextBox | The file(s) to copy. This can be a file path, or a variable containing a file, a list of files, a text path, or a list of text paths. Use the 'Get files in folder' action to populate a variable with a list of files | Not verified |
| Destination folder | input | EditableTextBox | The destination folder for the copied files | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The copied file(s) as a list of files | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

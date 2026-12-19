# Move file(s)

**Status:** partially_documented

**Catalog description:** Move one or more files into a destination folder

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| File(s) to move | input | EditableTextBox | The file(s) to move. This can be a file path, or a variable containing a file, a list of files, a textual path, or a list of text paths. Use the 'Get files in folder' action to populate a variable with a list of files | Not verified |
| Destination folder | input | EditableTextBox | The destination folder for the moved files | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The moved file(s) as a list of files | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

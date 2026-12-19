# Zip files

**Status:** partially_documented

**Catalog description:** Compress one or more files or folders into a zip archive

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Archive path | input | EditableTextBox | The full path of zip file to create. If the file already exists, this action adds the new zipped files and/or to the existing zip file. If the zip file already contains a file or folder with the same name, it will be overwritten. | Not verified |
| File(s) to zip | input | EditableTextBox | The full path of the file(s) or folder(s) to include in the zip file | Not verified |
| Archive comment | input | EditableTextBox | The comment to include in the zip file as a file property | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The zip file created by this action | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

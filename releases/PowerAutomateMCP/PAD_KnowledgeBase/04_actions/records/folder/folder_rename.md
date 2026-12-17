# Rename folder

**Status:** partially_documented

**Catalog description:** Change the name of a folder

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Folder to rename | input | EditableTextBox | Enter or choose the full path of the folder, or a variable containing the folder, to change its name | Not verified |
| New folder name | input | EditableTextBox | Enter the text, or a text variable, to be the new folder name | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The renamed folder object (which is a representation and can access the folder and all its information) | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

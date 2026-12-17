# Create folder

**Status:** partially_documented

**Catalog description:** Create a new folder

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Create new folder into | input | EditableTextBox | Enter or choose the full path of the folder, or a variable containing the folder, to create a new folder in | Not verified |
| New folder name | input | EditableTextBox | Enter the text, or a text variable, to be the name of the new folder | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The created folder object (which is a representation and can access the folder and all its information) | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

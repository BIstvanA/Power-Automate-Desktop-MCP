# Copy folder

**Status:** partially_documented

**Catalog description:** Copy a folder into a destination folder

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Folder to copy | input | EditableTextBox | Enter or choose the full path of the folder, or a variable containing the folder, to copy. If the folder path ends with a \ only the contents of the folder (files + subfolders) are copied. Otherwise, the folder itself (along with its contents) is copied as a subfolder into the destination folder. | Not verified |
| Destination folder | input | EditableTextBox | Enter or choose the full path of the folder, or a variable containing the folder, to be the destination folder | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The copied folder object (which is a representation and can access the folder and all its information) | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

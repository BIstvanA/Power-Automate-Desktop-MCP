# Get subfolders in folder

**Status:** partially_documented

**Catalog description:** Retrieve the list of subfolders in a folder

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Folder | input | EditableTextBox | Enter or choose the full path of the folder, or a variable containing the folder, to retrieve the list of subfolders from | Not verified |
| Folder filter | input | EditableTextBox | Choose a filter to limit the subfolders retrieved. This allows wild cards, for example, Doc* or Document?. To allow for multiple folder filters, separate the choices with a semi-colon, for example, Doc*;*. | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The retrieved subfolders as a list of folder objects | Not verified |

## Boolean options

Include subfolders:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

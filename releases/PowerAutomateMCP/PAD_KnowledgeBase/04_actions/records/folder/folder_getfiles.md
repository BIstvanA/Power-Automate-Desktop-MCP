# Get files in folder

**Status:** partially_documented

**Catalog description:** Retrieve the list of files in a folder

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Folder | input | EditableTextBox | Enter or choose the full path of the folder, or a variable containing the folder, to retrieve the list of files from | Not verified |
| File filter | input | EditableTextBox | Choose a filter to limit the files retrieved. This allows wild cards, for example, *.txt or document?.doc. To allow for multiple file filters, separate the choices with a semi-colon, for example, *.txt;*.exe. | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The retrieved files as a list of file objects | Not verified |

## Boolean options

Include subfolders:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

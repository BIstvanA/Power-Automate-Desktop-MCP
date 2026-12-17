# Display select file dialog

**Status:** partially_documented

**Catalog description:** Displays the select file dialog and prompts the user to select one or more files

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Dialog title | input | EditableTextBox | The dialog title | Not verified |
| Initial folder | input | EditableTextBox | The initial folder to open when browsing for a file. This is where the select file dialog action will start the user looking for the file(s) | Not verified |
| File filter | input | EditableTextBox | A filter to limit the files retrieved. This allows wild cards, for example "*.txt" or "document?.doc" (without the quotes). To allow the user to choose from multiple file filters, separate the choices with a semi-colon, for example "*.txt;*.exe" | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The file that will be selected through the dialog | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The text of the button pressed. The user will automatically be given the choice of Open or Cancel | Not verified |

## Boolean options

Keep file selection dialog always on top:; Allow multiple selection:; Check if file exists:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

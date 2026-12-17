# Display input dialog

**Status:** partially_documented

**Catalog description:** Displays a dialog box that prompts the user to enter text

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Input dialog title | input | EditableTextBox | The dialog title | Not verified |
| Input dialog message | input | EditableTextBox | The dialog message | Not verified |
| Default value | input | EditableTextBox | Specify the text to display by default. If the user wishes to change this, they can type over it. Otherwise the default text will be used | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The text entered by the user, or the default text | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The text of the button pressed. The user will automatically be given the choice of OK or Cancel | Not verified |

## Boolean options

Keep input dialog always on top:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

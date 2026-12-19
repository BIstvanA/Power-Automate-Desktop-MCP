# Display select date dialog

**Status:** partially_documented

**Catalog description:** Displays a dialog box that prompts the user to enter a date or date range

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Dialog title | input | EditableTextBox | The dialog title | Not verified |
| Dialog message | input | EditableTextBox | The dialog message | Not verified |
| Default value | input | EditableTextBox | The default value for the date | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The date entered by the user or the default date | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The text of the button pressed by the user. The user will automatically be given the choice of OK or Cancel | Not verified |

## Boolean options

Keep date selection dialog always on top:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

# Display select folder dialog

**Status:** partially_documented

**Catalog description:** Displays the select folder dialog and prompts the user to select a folder

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Dialog description | input | EditableTextBox | The description of the select folder dialog For example, "Please select the folder into which you wish to copy the files" | Not verified |
| Initial folder | input | EditableTextBox | The initial folder to open. This will be the default folder unless the user picks a new one | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The selected folder | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The text of the button pressed. The user will automatically be given the choice of OK or Cancel | Not verified |

## Boolean options

Keep folder selection dialog always on top:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

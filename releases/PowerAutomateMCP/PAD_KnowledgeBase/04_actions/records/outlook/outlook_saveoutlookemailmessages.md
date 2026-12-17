# Save Outlook email messages

**Status:** partially_documented

**Catalog description:** Save Outlook email messages given an account

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Account | input | EditableTextBox | The name of the Outlook account (data file name) to work with | Not verified |
| Email message(s) to save | input | EditableTextBox | The email message(s) to save. Use a variable populated by a 'Retrieve email messages from Outlook' action | Not verified |
| Save email message(s) to | input | EditableTextBox | The folder to save the messages to | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The file paths of the saved email messages for later processing | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

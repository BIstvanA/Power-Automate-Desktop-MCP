# Display select from list dialog

**Status:** partially_documented

**Catalog description:** Displays a dialog box with options that lets the user select from a list

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| IMAP server | input | EditableTextBox | The IMAP server address (e.g. imap.gmail.com) | Not verified |
| Port | input | EditableTextBox | The port to use for the IMAP server. Usually this is port 993 | Not verified |
| User name | input | EditableTextBox | The username of the email account to access | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The retrieved email message for later processing as a list of email message objects | Not verified |

## Boolean options

Enable SSL:; Accept untrusted certificates:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

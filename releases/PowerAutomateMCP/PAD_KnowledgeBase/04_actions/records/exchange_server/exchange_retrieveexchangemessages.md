# Retrieve Exchange email messages

**Status:** partially_documented

**Catalog description:** Retrieve email messages from the specified Exchange server

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| From contains | input | EditableTextBox | The full email address of the sender to retrieve messages from. Leave this attribute blank to retrieve all messages regardless of the sender | Not verified |
| To contains | input | EditableTextBox | The full email address(es) of the recipient(s) (separated by space if more than one) for the email messages to retrieve. Leave this attribute blank to retrieve all email messages regardless of the recipient(s) | Not verified |
| Subject contains | input | EditableTextBox | The key phrase to find within the email subject. Leave this attribute blank to retrieve all email messages regardless of their subject | Not verified |
| Body contains | input | EditableTextBox | The key phrase to find within the email body. Leave this attribute blank to retrieve all email messages regardless of their content | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The retrieved email messages for later processing as a list of Exchange mail messages objects | Not verified |

## Boolean options

Retrieve email messages from custom folder:; Mark as read:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

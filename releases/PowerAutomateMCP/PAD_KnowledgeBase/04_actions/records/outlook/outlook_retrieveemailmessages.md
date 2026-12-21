# Retrieve email messages from Outlook

**Status:** partially_documented

**Catalog description:** Retrieve email messages from an Outlook account

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Account | input | EditableTextBox | The name of the Outlook account (data file name) to work with | Not verified |
| Mail folder | input | EditableTextBox | The name of the folder to retrieve messages from. Enter the full folder path for subfolders (ex: Inbox\Work) | Not verified |
| From contains | input | EditableTextBox | The full email address of the sender whose messages to retrieve. Leave this attribute blank to retrieve all messages regardless of the sender. This might need to be in a X.500 format, depending on the email server configuration | Not verified |
| To contains | input | EditableTextBox | The full email address(es) of the recipient(s) (separated by space or semicolon if more than one) for the messages to retrieve. Leave this attribute blank to retrieve all messages regardless of the recipient(s). This might need to be in a X.500 format, depending on the email server configuration | Not verified |
| Body contains | input | EditableTextBox | The key phrase to find within the email body. Leave this attribute blank to retrieve all email messages regardless of their content | Not verified |
| Subject contains | input | EditableTextBox | The key phrase to find within the email subject. Leave this attribute blank to retrieve all email messages regardless of their subject | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The retrieved email messages for later processing. The variable contains a list of Outlook message objects | Not verified |

## Boolean options

Mark as read:; Read body as HTML:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

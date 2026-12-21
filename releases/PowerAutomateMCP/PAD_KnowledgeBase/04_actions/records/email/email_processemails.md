# Process email messages

**Status:** partially_documented

**Catalog description:** Move, delete or mark as unread an email message (or a list of email messages) retrieved by a Retrieve email  messages action

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Email message(s) to process | input | EditableTextBox | The email message or list of email messages to process. This should be a variable populated by a Retrieve email messages action | Not verified |
| Mail folder | input | EditableTextBox | The name of the mail folder to which the email messages will be moved | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

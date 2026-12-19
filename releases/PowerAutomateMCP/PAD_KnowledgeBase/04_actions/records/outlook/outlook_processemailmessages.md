# Process email messages in Outlook

**Status:** partially_documented

**Catalog description:** Move or delete an email message (or a list of email messages) retrieved by a 'Retrieve email messages from Outlook' action.

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Account | input | EditableTextBox | The name of the Outlook account (data file name) to work with | Not verified |
| Email messages to process | input | EditableTextBox | The email message(s) to process. Use a variable populated by a 'Retrieve email messages from Outlook' action | Not verified |
| Mail folder | input | EditableTextBox | The name of the folder to retrieve messages from. Enter the full folder path for subfolders (e.g., Inbox\Work) | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

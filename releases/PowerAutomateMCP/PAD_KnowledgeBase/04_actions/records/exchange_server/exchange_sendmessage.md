# Send Exchange email message

**Status:** partially_documented

**Catalog description:** Create and send a new email message

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| From | input | EditableTextBox | The sender's email address | Not verified |
| Sender display name | input | EditableTextBox | The sender's display name | Not verified |
| To | input | EditableTextBox | The email(s) of the recipient(s). To enter more than one email, separate the list of addresses by semi-colons | Not verified |
| CC | input | EditableTextBox | The email(s) of the CC recipient(s). To enter more than one email, separate the list of addresses by semi-colons | Not verified |
| BCC | input | EditableTextBox | The email(s) of the BCC (hidden) recipient(s). To enter more than one email, separate the list of addresses by semi-colons | Not verified |
| Subject | input | EditableTextBox | The subject of the email | Not verified |
| Body | input | EditableTextBox | The text of the body | Not verified |
| Attachment(s) | input | EditableTextBox | The full path of any attachment(s). Enclose multiple files in double quotes (") and separate them by a space character | Not verified |

## Boolean options

Body is HTML:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

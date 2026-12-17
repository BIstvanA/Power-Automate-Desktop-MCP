# Send email

**Status:** partially_documented

**Catalog description:** Creates and sends a new email message

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| From | input | EditableTextBox | The sender's email address | Not verified |
| Sender display name | input | EditableTextBox | The sender's display name | Not verified |
| To | input | EditableTextBox | The email address(es) of the recipient(s). If more than one email address is entered, the list of addresses should be separated by semi-colons | Not verified |
| CC | input | EditableTextBox | The email(s) of the Cc recipient(s). If more than one email address is entered, the list of addresses should be separated by semi-colons | Not verified |
| BCC | input | EditableTextBox | The email(s) of the BCC (hidden) recipient(s). If more than one email is entered, the list of addresses should be separated by semi-colons | Not verified |
| Subject | input | EditableTextBox | The subject of the email message | Not verified |
| Body | input | EditableTextBox | The body of the email message | Not verified |
| Attachment(s) | input | EditableTextBox | The full path of any attachment(s), or a file or a list of files. Multiple files should be enclosed in double quotes (") and separated by a space character | Not verified |

## Boolean options

Body Is HTML:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

# Send email message through Outlook

**Status:** partially_documented

**Catalog description:** Create and send a new email message through Outlook

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Account | input | EditableTextBox | The name of the Outlook account (data file name) to work with | Not verified |
| To | input | EditableTextBox | The email address(es) of the recipient(s). To enter more than one email address, separate the list of addresses by spaces or semicolons | Not verified |
| CC | input | EditableTextBox | The email address(es) of the CC recipient(s). To enter more than one email address, separate the list of addresses by spaces or semicolons | Not verified |
| BCC | input | EditableTextBox | The email address(es) of the BCC (hidden) recipient(s). To enter more than one email address, separate the list of addresses by spaces or semicolons | Not verified |
| Subject | input | EditableTextBox | The subject of the email message | Not verified |
| Body | input | EditableTextBox | The text of the body | Not verified |
| Attachment(s) | input | EditableTextBox | The full path of any attachment(s). Enclose multiple files in double quotes (") and separate them by a space character | Not verified |

## Boolean options

Body is HTML:; Save as draft:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

# Respond to Outlook message

**Status:** partially_documented

**Catalog description:** Respond to an Outlook message, by replying, replying to all or forwarding it

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Account | input | EditableTextBox | The name of the Outlook account (data file name) to work with | Not verified |
| Body | input | EditableTextBox | The text of the body | Not verified |
| Attachment(s) | input | EditableTextBox | The full path of any attachment(s). Enclose multiple files in double quotes (") and separate them by a space character | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

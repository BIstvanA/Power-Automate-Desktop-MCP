# Open FTP connection

**Status:** partially_documented

**Catalog description:** This action establishes a specific connection to a remote FTP server, and stores that connection as a variable for later use.

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Host | input | EditableTextBox | Enter the FTP server address here. | Not verified |
| Port | input | EditableTextBox | Enter the FTP server port here. | Not verified |
| Username | input | EditableTextBox | Specify the username of the FTP account to use | Not verified |
| Timeout | input | EditableTextBox | Set the time in seconds that you want to wait for the connection to be established before the action fails | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The FTP connection | Not verified |

## Boolean options

Active mode:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

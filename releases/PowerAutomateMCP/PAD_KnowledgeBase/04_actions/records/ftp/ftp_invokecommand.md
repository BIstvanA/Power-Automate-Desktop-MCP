# Invoke FTP command

**Status:** partially_documented

**Catalog description:** Invokes the given literal FTP command on the server

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| FTP command | input | EditableTextBox | The command to run along with any arguments. For example, you could run FEAT, or CHMOD here | Not verified |
| Valid reply code(s) | input | EditableTextBox | The code(s) that could be returned by the command, separated by semi-colon. If the FTP command returns a code that wasn't entered here, this action will throw an exception. Only applies over simple FTP or FTPS connections | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The actual code that was returned. Only applies over simple FTP or FTPS connections | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The text returned by the FTP server | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

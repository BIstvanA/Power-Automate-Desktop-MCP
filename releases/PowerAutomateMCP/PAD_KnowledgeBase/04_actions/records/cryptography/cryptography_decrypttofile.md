# Decrypt to file with AES

**Status:** partially_documented

**Catalog description:** Decrypt a string to a file with AES based on a specified key and an encoding format

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Text to decrypt | input | EditableTextBox | The text to decrypt in the form of a base64 string | Not verified |
| Decrypt to file | input | EditableTextBox | The file to save the decrypted text into | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The decrypted file for later processing | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

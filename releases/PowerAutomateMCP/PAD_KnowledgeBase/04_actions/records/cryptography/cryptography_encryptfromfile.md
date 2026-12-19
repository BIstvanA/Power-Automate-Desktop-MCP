# Encrypt from file with AES

**Status:** partially_documented

**Catalog description:** Encrypt the contents of a file with AES, using a key and a specified encoding format

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| File to encrypt | input | EditableTextBox | The text file that stores the contents to encrypt | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The text of the encrypted file for later processing | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

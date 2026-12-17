# Encrypt file with PGP

**Status:** partially_documented

**Catalog description:** Encrypts a file using a PGP public key provided as a file

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| File to encrypt | input | EditableTextBox | The full path to the file to encrypt | Not verified |
| Encrypted output file | input | EditableTextBox | The full path where the encrypted file will be saved | Not verified |
| Public key file | input | EditableTextBox | The path to the PGP public key file (.asc, .gpg, or .pgp) | Not verified |

## Boolean options

ASCII armor:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

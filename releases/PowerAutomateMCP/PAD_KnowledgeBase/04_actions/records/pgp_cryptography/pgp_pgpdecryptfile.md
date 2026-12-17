# Decrypt file with PGP

**Status:** partially_documented

**Catalog description:** Decrypts a PGP-encrypted file using a private key file and passphrase

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Encrypted file | input | EditableTextBox | The full path to the PGP-encrypted file to decrypt | Not verified |
| Decrypted output file | input | EditableTextBox | The full path where the decrypted file will be saved | Not verified |
| Private key file | input | EditableTextBox | The path to the PGP private key file (.asc, .gpg, or .pgp) | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

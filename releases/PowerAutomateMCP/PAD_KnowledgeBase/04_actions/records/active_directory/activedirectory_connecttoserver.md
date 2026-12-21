# Connect to server

**Status:** partially_documented

**Catalog description:** Connects to an Active Directory server

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| LDAP path | input | EditableTextBox | The LDAP path of the Active Directory server | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The parent of the Active Directory entry for use with later Active Directory actions | Not verified |

## Boolean options

Use authentication:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

# Get group members

**Status:** partially_documented

**Catalog description:** Gets the members of a group in the Active Directory

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Distinguished name | input | EditableTextBox | The distinguished name of the Active Directory entry | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The variable that holds the members of the group | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

# Open SQL connection

**Status:** partially_documented

**Catalog description:** Open a new connection to a database

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Connection string | input | EditableTextBox | The connection string to use to connect to the database | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | A handle for the new SQL connection | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

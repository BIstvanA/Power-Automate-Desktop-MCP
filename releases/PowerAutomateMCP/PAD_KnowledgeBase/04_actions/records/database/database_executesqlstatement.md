# Execute SQL statement

**Status:** partially_documented

**Catalog description:** Connect to a database and execute an SQL statement

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| SQL connection | input | EditableTextBox | The handle for the new SQL connection | Not verified |
| Timeout | input | EditableTextBox | The maximum amount of time to wait for a result from the database | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The result from the database in the form of a data table, with rows and columns | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

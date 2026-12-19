# Run Access query

**Status:** partially_documented

**Catalog description:** Runs a stored Access query

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Query name | input | EditableTextBox | The name of the stored Access query. Note that you must type the exact name of the query as it is stored in the specific Access database.  | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The result of the Select query execution, returning the output of the query in a data table. | Not verified |

## Boolean options

Contains parameters:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

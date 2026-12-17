# Retrieve data table column into list

**Status:** partially_documented

**Catalog description:** Convert the contents of a data table column into a list

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Data table | input | EditableTextBox | The data table with the column to convert into a list | Not verified |
| Column name or index | input | EditableTextBox | The column name, if column names are defined, or the index number of the column to retrieve | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The new list that holds the contents of the specified data table | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

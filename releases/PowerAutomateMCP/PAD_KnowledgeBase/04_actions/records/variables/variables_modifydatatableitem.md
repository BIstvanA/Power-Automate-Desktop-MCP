# Update data table item

**Status:** partially_documented

**Catalog description:** Update a data table row item on a defined column

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Data table | input | EditableTextBox | The data table variable to work with. This variable must have been previously specified by an action that produces a data table variable | Not verified |
| Column | input | EditableTextBox | The column name or index of the item to update | Not verified |
| Row | input | EditableTextBox | The row index of the item to update | Not verified |
| New value | input | EditableTextBox | The new value to update at the specified row index and column | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

# Find or replace in data table

**Status:** partially_documented

**Catalog description:** Finds and/or replaces data table values

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Data table | input | EditableTextBox | The data table variable to work with. This variable must have been previously specified by an action that produces a data table variable | Not verified |
| Text to find | input | EditableTextBox | The text to find in the data table | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The data table containing the row and column indexes for matches. | Not verified |

## Boolean options

All matches:; Find using a regular expression:; Match case:; Match entire cell contents:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

# Join data tables

**Status:** partially_documented

**Catalog description:** Joins two data tables based on the specified join rule

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| First data table | input | EditableTextBox | The first data table variable to work with. This variable must have been previously specified by an action that produces a data table variable | Not verified |
| Second data table | input | EditableTextBox | The second data table variable to work with. This variable must have been previously specified by an action that produces a data table variable | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The generated data table after the join operation | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

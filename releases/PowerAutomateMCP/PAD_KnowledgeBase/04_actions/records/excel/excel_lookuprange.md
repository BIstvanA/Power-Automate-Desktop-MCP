# Lookup range in Excel worksheet

**Status:** partially_documented

**Catalog description:** Finds and returns the result of Excel's LOOKUP function

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Lookup value | input | EditableTextBox | The value to lookup in the specified range of cells | Not verified |
| Cells name | input | EditableTextBox | The name of the cells range to search for the lookup value | Not verified |
| Cells name of results source | input | EditableTextBox | The name of the cells range from which the matching value is returned | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The value returned by the LOOKUP function | Not verified |

## Boolean options

Array form:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

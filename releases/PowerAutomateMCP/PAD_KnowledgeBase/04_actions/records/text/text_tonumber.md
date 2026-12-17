# Convert text to number

**Status:** partially_documented

**Catalog description:** Converts a text representation of a number to a variable that contains a numeric value

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Text to convert | input | EditableTextBox | A text variable containing only a number, to convert to a numeric value variable. Spaces are ignored, but non-number text throws an exception | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The new numeric value | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

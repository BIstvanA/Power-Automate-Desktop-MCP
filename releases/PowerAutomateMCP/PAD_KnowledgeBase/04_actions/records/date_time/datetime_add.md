# Add to datetime

**Status:** partially_documented

**Catalog description:** Adds (or subtracts) a specific number of seconds, minutes, hours or days to a datetime value

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Datetime | input | EditableTextBox | The datetime value to alter | Not verified |
| Add | input | EditableTextBox | The numeric value to add. To subtract a time, this value would be negative. For example, add -7 days here to go back one week | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The new, altered datetime value | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

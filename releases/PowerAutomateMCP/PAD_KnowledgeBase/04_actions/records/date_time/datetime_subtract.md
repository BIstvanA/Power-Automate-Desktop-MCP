# Subtract dates

**Status:** partially_documented

**Catalog description:** Finds the time difference between two given dates in days, hours, minutes, or seconds

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| From date | input | EditableTextBox | The datetime to subtract the first datetime from. This will be the base datetime, so generally put the later date/time in this attribute | Not verified |
| Subtract date | input | EditableTextBox | The datetime to subtract | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The difference in time as a numeric value | Not verified |

## Boolean options

None exposed.

## Error handling

No error-handling control exposed initially.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

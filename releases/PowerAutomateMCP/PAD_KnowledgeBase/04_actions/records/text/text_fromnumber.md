# Convert number to text

**Status:** partially_documented

**Catalog description:** Converts a number to text using a specified format

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Number to convert | input | EditableTextBox | A numeric value to convert to text | Not verified |
| Decimal places | input | EditableTextBox | The number of decimal places that will be included before truncation. Zeros can also be added to the end to pad the text in this way | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The formatted number as text | Not verified |

## Boolean options

Use thousands separator:

## Error handling

No error-handling control exposed initially.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

# Escape text for regular expression

**Status:** partially_documented

**Catalog description:** Escapes a minimal set of characters (\, *, +, ?, |, {, [, (,), ^, $,., #, and white space) by replacing them with their escape codes

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Text to escape | input | EditableTextBox | The text to escape | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The escaped text | Not verified |

## Boolean options

None exposed.

## Error handling

No error-handling control exposed initially.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

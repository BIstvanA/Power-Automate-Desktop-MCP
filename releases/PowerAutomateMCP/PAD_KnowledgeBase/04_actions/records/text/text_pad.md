# Pad text

**Status:** partially_documented

**Catalog description:** Creates a fixed length text by adding characters to the left or to the right of an existing text

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Text to pad | input | EditableTextBox | The text to lengthen | Not verified |
| Text for padding | input | EditableTextBox | The character or text that will be added to lengthen the original text | Not verified |
| Total length | input | EditableTextBox | The total character length of the final padded text. This means that the text for padding will be repeatedly added until the final text is of the specified length | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The new, padded text | Not verified |

## Boolean options

None exposed.

## Error handling

No error-handling control exposed initially.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

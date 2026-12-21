# Parse text

**Status:** partially_documented

**Catalog description:** Parses a text to find the first or all occurrences of a specified subtext or a regular expression pattern

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Text to parse | input | EditableTextBox | The text to parse | Not verified |
| Text to find | input | EditableTextBox | The subtext or a regular expression to search for | Not verified |
| Start parsing at position | input | EditableTextBox | The position to start looking for the 'Text to find'. The first position is zero, so use 0 to start from the beginning | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The position of the ‘Text to find’ into the ‘Text to parse’. Counting begins at 0, meaning the first position is 0. If the text is not found, expect a value of -1. | Not verified |

## Boolean options

Is regular expression:; First occurrence only:; Ignore case:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

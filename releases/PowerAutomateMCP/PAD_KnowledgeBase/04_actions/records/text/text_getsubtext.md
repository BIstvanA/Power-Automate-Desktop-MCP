# Get subtext

**Status:** partially_documented

**Catalog description:** Retrieves the subtext of a text value specifying the start index and length

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Original text | input | EditableTextBox | The text to retrieve a section of text from | Not verified |
| Character position | input | EditableTextBox | The position of the first character to retrieve. This is a zero-based index, counting from zero for the first character | Not verified |
| Number of chars | input | EditableTextBox | The number of characters to retrieve | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The retrieved subtext | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

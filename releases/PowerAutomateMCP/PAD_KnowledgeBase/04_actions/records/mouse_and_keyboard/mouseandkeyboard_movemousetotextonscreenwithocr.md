# Move mouse to text on screen (OCR)

**Status:** partially_documented

**Catalog description:** Moves the mouse over a text found on the screen or on the foreground window using OCR

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Text to find | input | EditableTextBox | The text to move the mouse over | Not verified |
| Occurrence | input | EditableTextBox | A positive number that will be used as the occurrence of the input text on screen | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The X coordinate of the point where the text is found on the screen. If the text is searched for in the foreground window, this is relative to the top left corner of the window | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The Y coordinate of the point where the text is found on the screen. If the text is searched for in the foreground window this is relative to the top left corner of the window | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The width of the area the text was found on | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The width of the area the text was found on | Not verified |

## Boolean options

Is regular expression:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

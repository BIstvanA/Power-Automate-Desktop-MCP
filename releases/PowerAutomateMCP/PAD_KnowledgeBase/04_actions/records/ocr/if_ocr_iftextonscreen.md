# If text on screen (OCR)

**Status:** partially_documented

**Catalog description:** Marks the beginning of a conditional block of actions depending on whether the text specified appears on the screen or not using OCR

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Text to find | input | EditableTextBox | The text to search for in the specified source | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The X coordinate of the point where the text appears on the screen. If the search is performed in the foreground window, the returned coordinate is relative to the top left corner of the window | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The X coordinate of the point where the text appears on the screen. If the search is performed in the foreground window, the coordinate returned is relative to the top left corner of the window | Not verified |

## Boolean options

Is regular expression:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

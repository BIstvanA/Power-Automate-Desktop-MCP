# Move mouse to image

**Status:** partially_documented

**Catalog description:** Moves the mouse over an image found on screen or on the foreground window

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The X coordinate of the point where the image is found on the screen. If the image is being searched for on the foreground window, the coordinate returned is relative to the top left corner of the window | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The Y coordinate of the point where the image is found on the screen. If the image is being searched for on the foreground window, the coordinate returned is relative to the top left corner of the window | Not verified |

## Boolean options

Send a click after moving mouse:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

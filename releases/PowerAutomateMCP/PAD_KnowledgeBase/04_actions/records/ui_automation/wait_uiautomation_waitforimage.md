# Wait for image

**Status:** partially_documented

**Catalog description:** This action waits until a specific image appears on the screen or on the foreground window

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Tolerance | input | EditableTextBox | Specify how much the image specified can differ from the original one. For basic image matching algorithm, the recommended tolerance is 10 while for advanced, it's 4. | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The X coordinate of the point where the text was found on the screen. If the text has been search in the foreground window this is relative to the top left corner of the window. | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The Y coordinate of the point where the text was found on the screen. If the text has been search in the foreground window this is relative to the top left corner of the window. | Not verified |

## Boolean options

Wait for all images:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

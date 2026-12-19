# Create new tab

**Status:** partially_documented

**Catalog description:** Create a new tab and navigate to the given URL (supported in Microsoft Edge, Chrome and Firefox)

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| URL to navigate to | input | EditableTextBox | Enter the URL, or a variable containing the URL, to navigate to | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The new web browser instance to use with web automation actions | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

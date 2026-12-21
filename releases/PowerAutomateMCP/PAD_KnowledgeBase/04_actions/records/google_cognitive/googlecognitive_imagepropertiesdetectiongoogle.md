# Image properties detection

**Status:** partially_documented

**Catalog description:** Invokes the Google Cloud Vision service named 'Image Properties Detection'

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| API key | input | EditableTextBox | The Google Cloud API key be use for this API call | Not verified |
| Image file | input | EditableTextBox | The full path (folder plus filename) of the image file to transmit | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The API response results | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The status code returned | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

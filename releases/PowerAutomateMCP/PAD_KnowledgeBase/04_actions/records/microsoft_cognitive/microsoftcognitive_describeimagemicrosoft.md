# Describe image

**Status:** partially_documented

**Catalog description:** Invokes the Microsoft Cognitive service named 'Describe Image'

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Subscription key | input | EditableTextBox | The subscription key to use for this API call | Not verified |
| Image file | input | EditableTextBox | The full path (folder plus filename) of the image file to transmit | Not verified |
| Max candidates | input | EditableTextBox | The maximum number of candidate descriptions to return. The default is 1 | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The API response results | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The status code returned | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

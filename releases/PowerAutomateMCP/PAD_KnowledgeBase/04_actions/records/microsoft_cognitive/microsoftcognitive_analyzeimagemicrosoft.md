# Analyze image

**Status:** partially_documented

**Catalog description:** Invokes the Microsoft Cognitive service named 'Analyze Image'

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Subscription key | input | EditableTextBox | The subscription key to use for this API call | Not verified |
| Image file | input | EditableTextBox | The full path (folder plus filename) of the image file to transmit | Not verified |
| Visual features | input | EditableTextBox | A text value indicating what visual feature types to return. You should separate multiple values with commas. For example: categories, tags, description | Not verified |
| Details | input | EditableTextBox | A text value indicating which domain-specific details to return. You should separate multiple values with commas. | Not verified |
| Language | input | EditableTextBox | A text value indicating which language to return. The service will return recognition results in the specified language | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The API response results | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | Τhe status code returned | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

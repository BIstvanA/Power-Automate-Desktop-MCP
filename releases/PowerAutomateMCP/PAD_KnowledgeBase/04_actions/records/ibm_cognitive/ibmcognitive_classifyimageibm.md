# Classify Image

**Status:** partially_documented

**Catalog description:** Invokes the IBM service named 'Classify Image'

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| API key | input | EditableTextBox | The API key to use for this call | Not verified |
| Version date | input | EditableTextBox | The release date of the API to use | Not verified |
| Instance ID | input | EditableTextBox | The instance ID of the service. | Not verified |
| Image file path | input | EditableTextBox | The path to the image to be analyzed | Not verified |
| Owners | input | EditableTextBox | The classifiers to use as a comma separated list | Not verified |
| Classifier IDs | input | EditableTextBox | The classifier IDs to use as a comma separated list | Not verified |
| Threshold | input | EditableTextBox | The minimum score a class must have to be displayed in the response as a floating value | Not verified |
| Language | input | EditableTextBox | The language of the output | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The results of the API call | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The status code of the API call | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

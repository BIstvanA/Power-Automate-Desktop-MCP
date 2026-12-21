# Identify language

**Status:** partially_documented

**Catalog description:** Invokes the IBM service named 'Identify Language'

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| API key | input | EditableTextBox | The API key to use for this call | Not verified |
| Version date | input | EditableTextBox | The release date of the API to use | Not verified |
| Instance ID | input | EditableTextBox | The Instance ID of the service. | Not verified |
| Text | input | EditableTextBox | The text to analyze | Not verified |
| Content type | input | EditableTextBox | The format of the requested values | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The results of the API call | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The status code of the  API call | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

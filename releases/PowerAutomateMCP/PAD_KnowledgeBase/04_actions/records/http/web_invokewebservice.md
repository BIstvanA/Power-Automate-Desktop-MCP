# Invoke web service

**Status:** partially_documented

**Catalog description:** Invokes a web service and stores the response text

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| URL | input | EditableTextBox | The URL of the web service | Not verified |
| Accept | input | EditableTextBox | The acceptable content type for the response of the web service | Not verified |
| Custom headers | input | EditableTextBox | The custom headers to be included in the request that will be sent to the web service | Not verified |
| Content type | input | EditableTextBox | The content type of the request that will be sent to the web service | Not verified |
| Request body | input | EditableTextBox | The body of the request that will be sent to the web service | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The HTTP headers of the response | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The web service response text | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The status code returned | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

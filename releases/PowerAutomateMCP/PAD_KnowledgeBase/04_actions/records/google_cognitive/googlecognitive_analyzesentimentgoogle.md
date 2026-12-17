# Analyze sentiment

**Status:** partially_documented

**Catalog description:** Invokes the Google Cloud Natural Language service named 'Analyze Sentiment'

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| API key | input | EditableTextBox | The Google Cloud API key to use for this API call | Not verified |
| File path | input | EditableTextBox | The full path (folder plus filename) of the document to transmit | Not verified |
| Language | input | EditableTextBox | The language of the text | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The API response results | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The status code returned | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

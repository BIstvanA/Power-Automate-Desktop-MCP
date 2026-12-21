# Spell check

**Status:** partially_documented

**Catalog description:** Invokes the Microsoft Cognitive service named 'Bing Spell Check'

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Subscription key | input | EditableTextBox | The subscription key to use for this API call | Not verified |
| Text | input | EditableTextBox | The text or the list of texts to send | Not verified |
| Mode | input | EditableTextBox | Specify the spell-check mode | Not verified |
| Mkt | input | EditableTextBox | For proof mode, the only supported language codes are: en-us, es-es, pt-br. For spell mode, all language codes are supported | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The API response results | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The status code returned | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

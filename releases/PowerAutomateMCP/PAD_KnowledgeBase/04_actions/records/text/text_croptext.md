# Crop text

**Status:** partially_documented

**Catalog description:** Retrieves a text value that occurs before, after or between the specified text flag(s) in a given text

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Original text | input | EditableTextBox | The text to retrieve a section of text from | Not verified |
| End flag | input | EditableTextBox | The retrieved text will be before this flag. The flag can be any character or text | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The new cropped text | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | Indicates if flag(s) found or not | Not verified |

## Boolean options

Ignore case:

## Error handling

No error-handling control exposed initially.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

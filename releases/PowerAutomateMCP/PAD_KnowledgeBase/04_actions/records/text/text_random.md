# Create random text

**Status:** partially_documented

**Catalog description:** Generates a text of specified length consisting of random characters. This can be useful for generating passwords

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Minimum length | input | EditableTextBox | The minimum length of the random text. For a certain length of text, set the minimum and maximum values to that number | Not verified |
| Maximum length | input | EditableTextBox | The maximum length of the random text. For a certain length of text, set the minimum and maximum values to that number | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The generated random text | Not verified |

## Boolean options

Use uppercase letters (A-Z):; Use lowercase letters (a-z):; Use digits (0-9):; Use symbols ( , . < > ? ! + - _ # $ ^ ):

## Error handling

No error-handling control exposed initially.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

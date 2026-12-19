# Replace text

**Status:** partially_documented

**Catalog description:** Replaces all occurrences of a specified subtext with another text. It can also be used with regular expressions

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Text to parse | input | EditableTextBox | The text to parse | Not verified |
| Text to find | input | EditableTextBox | The subtext or a regular expression to search for | Not verified |
| Replace with | input | EditableTextBox | The text or a regular expression to replace found text | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The new updated text | Not verified |

## Boolean options

Use regular expressions for find and replace:; Ignore case:; Activate escape sequences:

## Error handling

No error-handling control exposed initially.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

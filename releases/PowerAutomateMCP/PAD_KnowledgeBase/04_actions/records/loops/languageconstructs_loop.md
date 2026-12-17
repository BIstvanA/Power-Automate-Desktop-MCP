# Loop

**Status:** partially_documented

**Catalog description:** Iterates a block of actions for a specified number of times

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Start from | input | EditableTextBox | Set the starting point of the loop counter. | Not verified |
| End to | input | EditableTextBox | Set the ending point of the loop counter. | Not verified |
| Increment by | input | EditableTextBox | Set the increment that the loop counter variable is increased by. | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The value name that will store the current index, starting at the start from value. The value will change by the increment with each iteration. | Not verified |

## Boolean options

None exposed.

## Error handling

No error-handling control exposed initially.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

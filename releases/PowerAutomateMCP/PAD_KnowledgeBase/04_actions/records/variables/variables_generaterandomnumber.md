# Generate random number

**Status:** partially_documented

**Catalog description:** Generate a random number or a list of random numbers that fall between a minimum and maximum value

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Minimum value | input | EditableTextBox | The lower boundary for the random number(s) to generate | Not verified |
| Maximum value | input | EditableTextBox | The upper boundary for the random number(s) to generate | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The newly generated random number | Not verified |

## Boolean options

Generate multiple numbers:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

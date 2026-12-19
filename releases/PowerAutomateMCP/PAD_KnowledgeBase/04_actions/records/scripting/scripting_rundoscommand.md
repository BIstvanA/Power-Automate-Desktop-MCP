# Run DOS command

**Status:** partially_documented

**Catalog description:** Runs a DOS command or console application in invisible mode and retrieves its output upon completion

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| DOS command or application | input | EditableTextBox | The name of DOS command or a console application, with arguments if applicable | Not verified |
| Working folder | input | EditableTextBox | The full path of the folder to work out of, if applicable | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The text output from the DOS command or application | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The text describing the errors occurred (if any) during the execution of the DOS command or application | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The command or application exit code. This will be a numeric value | Not verified |

## Boolean options

Fail after timeout:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

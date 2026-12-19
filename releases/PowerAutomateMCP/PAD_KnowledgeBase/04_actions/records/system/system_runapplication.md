# Run application

**Status:** partially_documented

**Catalog description:** Executes an application or opens a document by executing the associated application

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Application path | input | EditableTextBox | The executable file as a complete file path | Not verified |
| Command line arguments | input | EditableTextBox | Add extra arguments that would go after the executable file name. For example, enter notepad.exe in the application path and a specific text file in the command line arguments | Not verified |
| Working folder | input | EditableTextBox | The full path of the folder to work out of, if applicable. | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The process ID output | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

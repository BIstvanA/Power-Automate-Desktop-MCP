# Merge PDF files

**Status:** partially_documented

**Catalog description:** Merges multiple PDF files into a new one

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| PDF files | input | EditableTextBox | The files to merge. Enclose multiple files in double quotes (") and separate them by a delimiter, or use a list of files | Not verified |
| Merged PDF path | input | EditableTextBox | The path to store the merged PDF | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The merged PDF file | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

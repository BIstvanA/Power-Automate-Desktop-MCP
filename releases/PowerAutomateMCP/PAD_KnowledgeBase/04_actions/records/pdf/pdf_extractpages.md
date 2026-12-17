# Extract PDF file pages to new PDF file

**Status:** partially_documented

**Catalog description:** Extract pages from a PDF file to a new PDF file

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| PDF file | input | EditableTextBox | The PDF file to extract pages from. Enter a file path, a variable containing a file or a text path | Not verified |
| Page selection | input | EditableTextBox | The index numbers of the pages to keep (e.g. 1,3,17-24 ) | Not verified |
| Extracted PDF file path | input | EditableTextBox | The path to store the extracted PDF file | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The new PDF file | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

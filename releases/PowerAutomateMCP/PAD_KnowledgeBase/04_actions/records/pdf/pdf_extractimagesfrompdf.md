# Extract images from PDF

**Status:** partially_documented

**Catalog description:** Extract images from a PDF file

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| PDF file | input | EditableTextBox | The PDF file to extract images from. Enter a file path, a variable containing a file or a text path | Not verified |
| Image name(s) | input | EditableTextBox | How the image name(s) starts. Extracted image name(s) example: GivenName_1, GivenName_2 | Not verified |
| Save image(s) to | input | EditableTextBox | The folder to save the extracted images as .png files | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

# Click download link on web page

**Status:** partially_documented

**Catalog description:** Click on a link in a web page that results in downloading a file

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Destination folder | input | EditableTextBox | Enter or choose the full path of the folder, or a variable containing the folder, to save the downloaded file to | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The file on the disk where the download is saved. This is a filepath that consists of the download folder as specified above plus the name of the file as provided by the web server. | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

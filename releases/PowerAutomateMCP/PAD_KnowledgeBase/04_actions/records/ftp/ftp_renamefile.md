# Rename FTP File

**Status:** partially_documented

**Catalog description:** Renames a file that resides on an FTP server

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| New file name | input | EditableTextBox | The new name for the file. Enter a name with a path to move the file to that location. If the location doesn't exist, the action will throw an exception | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

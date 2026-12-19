# Upload folder(s) to FTP

**Status:** partially_documented

**Catalog description:** Uploads one or more folders to an FTP server

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Folder(s) to upload | input | EditableTextBox | The folder(s) to upload. The folders being uploaded should not already exist within the active directory of the FTP server | Not verified |
| Remote location | input | EditableTextBox | The location where the folders should be uploaded | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

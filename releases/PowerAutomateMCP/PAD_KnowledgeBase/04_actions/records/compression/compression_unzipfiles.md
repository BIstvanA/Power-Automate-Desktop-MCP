# Unzip files

**Status:** partially_documented

**Catalog description:** Uncompress one or more files or folders contained in a zip archive

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Archive path | input | EditableTextBox | The full path of a zip file to extract | Not verified |
| Destination folder | input | EditableTextBox | The full path of the folder to extract the archive to. This overwrites files in the folder with the same name as a file in the archive | Not verified |
| Include mask | input | EditableTextBox | The filter to limit the files extracted to those entered here. This allows wild cards, for example '*.txt' or 'document?.doc' (without the quotes). To allow multiple file filters, separate the choices with a semi-colon, for instance, '*.txt;*.exe' | Not verified |
| Exclude mask | input | EditableTextBox | Specify the filter to limit the extracted files. This allows wild cards, for example, '*.txt' or 'document?.doc' (without the quotes). To allow multiple file filters, separate the choices with a semi-colon, for instance, '*.txt;*.exe' | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

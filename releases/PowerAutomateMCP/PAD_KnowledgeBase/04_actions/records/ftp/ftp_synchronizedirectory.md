# Synchronize directories

**Status:** partially_documented

**Catalog description:** Synchronize the files and subdirectories of a given folder with a given remote FTP directory

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Local folder | input | EditableTextBox | Name of the local folder to be synchronized | Not verified |
| Time difference in hours | input | EditableTextBox | Time difference in hours of the remote server in case it operates on a different Time Zone. | Not verified |
| Time difference in minutes | input | EditableTextBox | Time difference in minutes of the remote server in case it operates on a different Time Zone. | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | List of files that initially existed in the source and after the synchronization process were added to the target. | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | List of files that initially existed in both the source and the target and after the synchronization process were added to the target. | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | List of files that initially existed in the target directory and after the synchronization process were deleted. | Not verified |

## Boolean options

Delete if source is absent:; Include subdirectories:; Time difference ahead:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

# Ping

**Status:** partially_documented

**Catalog description:** Sends a message to determine whether a remote computer is accessible over the network

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Host name | input | EditableTextBox | The name of the remote computer or an IP address | Not verified |
| Timeout | input | EditableTextBox | The maximum number of milliseconds to wait for the Ping reply message | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The status of the ping message (success or failure) | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The number of milliseconds taken for the Ping to complete | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

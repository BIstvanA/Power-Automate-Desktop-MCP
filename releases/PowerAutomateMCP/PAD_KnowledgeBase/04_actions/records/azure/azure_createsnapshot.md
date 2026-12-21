# Create snapshot

**Status:** partially_documented

**Catalog description:** Creates a snapshot from the specified disk

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Snapshot name | input | EditableTextBox | The name of the snapshot to create | Not verified |
| Resource group | input | EditableTextBox | The resource group where the snapshot will be created | Not verified |
| Location | input | EditableTextBox | The location where the new disk will be created | Not verified |
| Source disk | input | EditableTextBox | The name of the managed disk that will be used as source data | Not verified |
| Source disk's resource group | input | EditableTextBox | The resource group of the managed disk that will be used as source data | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The created snapshot | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

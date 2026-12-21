# Create managed disk

**Status:** partially_documented

**Catalog description:** Creates a managed disk

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Disk name | input | EditableTextBox | The name of the managed disk to create | Not verified |
| Resource group name | input | EditableTextBox | The resource group of the disk | Not verified |
| Location | input | EditableTextBox | The location where the new disk is created | Not verified |
| Disk size in GB | input | EditableTextBox | Size of the disk in GB | Not verified |
| Availability zone | input | EditableTextBox | The availability zone for the managed disk | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The created managed disk | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

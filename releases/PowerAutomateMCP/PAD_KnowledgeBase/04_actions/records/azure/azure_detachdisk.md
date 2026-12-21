# Detach disk

**Status:** partially_documented

**Catalog description:** Detaches the disk from the virtual machine with the specified name and resource group

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Virtual machine name | input | EditableTextBox | The VM from where the disk will be detached | Not verified |
| Virtual machine's resource group | input | EditableTextBox | The resource group of the VM | Not verified |
| Disk name | input | EditableTextBox | The name of the disk to detach | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

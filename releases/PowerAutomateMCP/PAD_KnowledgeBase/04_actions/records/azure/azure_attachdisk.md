# Attach disk

**Status:** partially_documented

**Catalog description:** Attaches an existing disk to the virtual machine with the specified name and resource group

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Virtual machine name | input | EditableTextBox | The VM where the disk will be attached | Not verified |
| VM resource group | input | EditableTextBox | The resource group of the VM | Not verified |
| Disk name | input | EditableTextBox | The name of the disk to attach | Not verified |
| Disk's resource group | input | EditableTextBox | The resource group of the disk | Not verified |

## Boolean options

Disk is managed:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

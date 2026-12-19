# Stop virtual machine

**Status:** partially_documented

**Catalog description:** Stops the virtual machine and deallocates the related hardware (CPU and memory) and network resources

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Virtual machine name | input | EditableTextBox | The name of the virtual machine | Not verified |
| Resource group | input | EditableTextBox | The resource group of the virtual machine | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

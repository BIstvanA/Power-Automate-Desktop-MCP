# Create resource group

**Status:** partially_documented

**Catalog description:** Creates a new resource group

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Resource group name | input | EditableTextBox | The name of the resource group | Not verified |
| Location | input | EditableTextBox | The location where the new resource group will be created | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The created resource group | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

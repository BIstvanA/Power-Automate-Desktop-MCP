# Get details of SAP UI element

**Status:** partially_documented

**Catalog description:** Gets the value of a SAP UI element's attribute in a SAP window. 

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| SAP element ID | input | EditableTextBox | The SAP element’s ID. This parameter determines the UI element in SAP that action will interact with. You may use the below button for indication the SAP UI element in the SAP screen or insert the value manually.  | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The value of the SAP UI element's attribute. | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

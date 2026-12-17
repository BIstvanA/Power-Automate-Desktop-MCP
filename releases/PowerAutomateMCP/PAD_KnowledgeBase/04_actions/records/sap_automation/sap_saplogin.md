# Launch SAP

**Status:** partially_documented

**Catalog description:** Launching SAP GUI application and connect to a SAP system.

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Server description | input | EditableTextBox | Specifies SAP system name or IP address for connection.  | Not verified |
| Client | input | EditableTextBox | Specifies SAP client number for connection. | Not verified |
| Username | input | EditableTextBox | Specifies SAP user ID for login. | Not verified |
| Language | input | EditableTextBox | Specifies SAP login language for user interface. | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The SAP instance to use with SAP automation actions. The SAP instance refers to the specific SAP window. | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | Whether the SAP login being performed with the specific action is terminated or not | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

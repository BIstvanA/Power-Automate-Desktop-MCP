# Get table range from Excel worksheet

**Status:** partially_documented

**Catalog description:** Retrieves the range of a table in the active worksheet of an Excel instance

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Table Name | input | EditableTextBox | Specify the name of the table in Excel | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The numeric value of the table's first column | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The numeric value of the table's first row | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The numeric value of the table's last column | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The numeric value of the table's last row | Not verified |

## Boolean options

Is pivot:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

# Read Access table

**Status:** partially_documented

**Catalog description:** Reads an Access table

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Table name | input | EditableTextBox | The name of the Access table. Note that you must type the exact name of the table as it is stored in the specific Access database. | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The result of the read query | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

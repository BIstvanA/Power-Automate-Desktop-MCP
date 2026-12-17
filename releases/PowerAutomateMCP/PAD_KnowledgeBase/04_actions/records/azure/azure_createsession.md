# Create session

**Status:** partially_documented

**Catalog description:** Creates an Azure session using service principal

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Client ID  | input | EditableTextBox | The client Id of the application, also known as application Id, which identifies the application that is using the token | Not verified |
| Tenant ID | input | EditableTextBox | The directory ID of the Azure Active Directory | Not verified |
| Subscription ID | input | EditableTextBox | The Azure subscription ID. If not provided, the default subscription will be used | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The created Azure client  | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

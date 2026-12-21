# Execute XPath expression

**Status:** partially_documented

**Catalog description:** Extract values from an XML document based on the provided XPath query

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| XML document to parse | input | EditableTextBox | The XML as text or a previously defined variable that contains the XML document to parse | Not verified |
| XPath query | input | EditableTextBox | The XPath expression to execute against the XML document | Not verified |
| Produced variable (label not exposed) | output | ActionDialogVariableEditableTextBox | The extracted node(s) as a list of XML nodes | Not verified |

## Boolean options

Get first value only:

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

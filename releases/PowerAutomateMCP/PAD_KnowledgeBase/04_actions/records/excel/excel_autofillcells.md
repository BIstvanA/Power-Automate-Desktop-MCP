# Auto fill cells in Excel worksheet

**Status:** partially_documented

**Catalog description:** Auto fills a range with data, based on the data of another range, in the active worksheet of an Excel instance

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Source cells name | input | EditableTextBox | Name representing the source range for auto filling | Not verified |
| Destination cells name | input | EditableTextBox | Name representing the destination range to auto fill. The source range should begin from the same cell and should be included in the destination range | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

# Write to Excel worksheet

**Status:** partially_documented

**Catalog description:** Writes a value into a cell, a named cell or a range of cells of an Excel instance

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Value to write | input | EditableTextBox | Enter the text, number or variable to insert. If the variable contains a table, it will fill in cells to the right and below overwriting existing data, and a list will fill in cells below | Not verified |
| Column | input | EditableTextBox | The column number or letter for the cell to write to | Not verified |
| Row | input | EditableTextBox | The row of the cell to write to. The numbering starts from 1, meaning that the index of the first worksheet is 1, of the second is 2 etc. | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

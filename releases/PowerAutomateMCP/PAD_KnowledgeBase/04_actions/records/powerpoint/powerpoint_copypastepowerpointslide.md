# Copy and paste slide in PowerPoint

**Status:** partially_documented

**Catalog description:** Copies a slide from one PowerPoint presentation and pastes it into another (or the same) presentation

## Initially visible fields

| Label | Direction | Control ID | Help | Type / default / required |
|---|---|---|---|---|
| Source slide position | input | EditableTextBox | The position of the slide to copy (1-based index) | Not verified |
| Destination slide position | input | EditableTextBox | The position where the slide will be pasted (1-based index) | Not verified |

## Boolean options

None exposed.

## Error handling

On error control observed; not expanded.

## Evidence and limits

Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.

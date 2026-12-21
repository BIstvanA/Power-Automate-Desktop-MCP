# Structured adapter coverage

The structured adapter registry contains **33** completed semantic adapter entries:
5 preserved existing adapters and 28 newly resolved catalog actions.

Native Windows verification remains pending for the 28 Phase 1 additions. The source
implementation may insert them through the existing PAD dialog route, but no live
PAD evidence is claimed for these entries.

| Action | Catalog action ID | Parameters | Output | Offline | Native status |
|---|---|---|---|---|---|
| Set variable | pad.action.a633c97a2e9e1fcfddd0 | variable, value | variable | Passed | Existing Windows evidence |
| Wait | pad.action.d92bdc890816337fe6e9 | seconds | none | Passed | Existing Windows evidence |
| Get current date and time | pad.action.419ced964b58581be4d9 | none | CurrentDateTime | Passed | Existing Windows evidence |
| Generate random number | pad.action.3f2a2b8489211fcf708e | minimum, maximum | RandomNumber | Passed | Existing Windows evidence |
| Display message | pad.action.4004cd0409db6f0367b0 | title, message, auto_close_seconds | ButtonPressed | Passed | Existing Windows evidence |
| Get files in folder | pad.action.dd90cf251976a5ad025b | folder, file_filter, include_subfolders, output_variable | output_variable | Passed | Pending |
| Copy file(s) | pad.action.fbb5e7da8870ae51e1e8 | source_files, destination_folder, existing_file_behavior, output_variable | output_variable | Passed | Pending |
| Move file(s) | pad.action.bbca913a3b1643635ef2 | source_files, destination_folder, existing_file_behavior, output_variable | output_variable | Passed | Pending |
| Rename file(s) | pad.action.f10153233540b61dd95a | source_files, new_filename, rename_mode, keep_extension, output_variable | output_variable | Passed | Pending |
| Delete file(s) | pad.action.15d924ceb0e0de790c39 | source_files, access_denied_behavior | none | Passed | Pending |
| If file exists | pad.action.dce7b601d0f00de4c441 | file_path, condition | none | Passed | Pending |
| Get file path part | pad.action.53f1e6b2fe67439742e0 | file_path, output_* names | multiple observed outputs | Passed | Pending |
| Create folder | pad.action.6f46decc2366df57efc9 | parent_folder, folder_name, full_folder_path, output_variable | output_variable | Passed | Pending |
| Delete folder | pad.action.eec02b8644a15ea8dc0a | folder_path | none | Passed | Pending |
| If folder exists | pad.action.6d02a6248c65a41460e4 | folder_path, condition | none | Passed | Pending |
| If | pad.action.5275f1443c5ba63a5588 | first_operand, second_operand, operator | none | Passed | Pending |
| Else if | pad.action.cadf08adde09d70d8afc | first_operand, second_operand, operator | none | Passed | Pending |
| Else | pad.action.761aa32dfd511863803c | none | none | Passed | Pending |
| For each | pad.action.41f9c83787b0bd8e0142 | collection, iteration_variable | iteration_variable | Passed | Pending |
| Loop | pad.action.9f2e49df8356ed7a206d | start, end, increment, iteration_variable | iteration_variable | Passed | Pending |
| Next loop | pad.action.7adc8f8e930b16584bb8 | none | none | Passed | Pending |
| Exit loop | pad.action.e9c1dc32d35cc2c94e29 | none | none | Passed | Pending |
| Increase variable | pad.action.f0eb5b7e64d29ac5a809 | variable, increment | none | Passed | Pending |
| Create new list | pad.action.06d162b52f0e0923812e | output_variable | output_variable | Passed | Pending |
| Add item to list | pad.action.f5970c2f660931ee18bf | item, list | none | Passed | Pending |
| Split text | pad.action.80387650332ed2045cc1 | text, delimiter, times, use_regular_expression, regular_expression, output_variable | output_variable | Passed | Pending |
| Write text to file | pad.action.f64398b0a7c37a5f407f | file_path, text, append, encoding, append_newline | none | Passed | Pending |
| Convert datetime to text | pad.action.de22a99f7fba16009d96 | datetime, format, output_variable | output_variable | Passed | Pending |
| Label | pad.action.2316754eea9050818f6f | name | none | Passed | Catalog-only mapping pending |
| Go to | pad.action.6348e31401cbb84b06c8 | target_label | none | Passed | Catalog-only mapping pending |
| Stop flow | pad.action.1fbf2d51d9e3f771fbd6 | none | none | Passed | Catalog-only mapping pending |
| On block error | pad.action.a0b09be03fb6a75a2009 | error_behavior, error_route, output_error_variable | output_error_variable | Passed | Catalog-only mapping pending |
| Get last error | pad.action.7dfff499f97b86df595c | output_variable | output_variable | Passed | Dialog partially observed |

## Implementation locations

- Shared schemas and native mappings: `pad_mcp/authoring.py`
- Semantic validation and expression preservation: `pad_mcp/semantic.py`
- Catalog projection and route discovery: `pad_mcp/schema_registry.py`
- Batch dispatch: `pad_mcp/authoring.py` and `server.py`
- MCP discovery: `server.py`
- Regressions: `tests/test_structured_expansion.py`
- Real-world fixture: `tests/fixtures/real_world_file_processing.json`

## Known limitations

Catalog-only actions, conditional choices, advanced write modes and several conditional
fields do not yet have enough observed native control evidence for safe UIA binding.
The implementation fails closed when such evidence is required. These entries must not
be described as native-verified.

## Consolidated Windows validation

1. Install a disposable supported PAD build and create a synthetic flow named
   `MCP_Synthetic_File_Processing`; enable UI writes only for that title.
2. Create synthetic folders and files outside user-owned data.
3. Call `pad_add_action` or `pad_batch_add_actions` with `dry_run=true` first.
4. Author a `Get files in folder`, file existence, file operation, condition, loop,
   text, variable/list and error-handling sequence. Verify each dialog, output name,
   save, and visible inventory before proceeding.
5. Verify nested If/Else if/Else, For each, numeric Loop, nested conditions and
   On block error structure. Confirm PAD-generated End rows; do not claim synthetic End
   insertion.
6. Save and reopen the disposable flow. Verify visible rows, output names and
   save/reopen separately. Do not run production flows.

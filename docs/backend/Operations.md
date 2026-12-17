# Operating Power Automate MCP

[Home](README.md) | [Tool reference](Tools.md) | [Configuration](Development.md)

## Read a flow safely

1. Call `pad_health_check`. A quarantined worker requires a restart after manual inspection. Use `pad_get_installed_version` to distinguish the installed PAD build from the MCP server version.
2. Select a visible designer from `pad_list_windows`. Call `pad_connect` with that handle. Connection records a window reference and does not bring it to the foreground. Check the selection with `pad_get_status`.
3. Compare `pad_inspect_flow` with `pad_get_flow_actions`. The latter can contain visible parameter text. Avoid copying it to logs. Use `pad_validate_flow` to check visible errors and count coverage. A passing result requires a complete single-subflow snapshot and zero visible errors. It cannot certify runtime behavior.
4. Call `pad_disconnect` when done. Closing or switching designers can invalidate previously collected references.

### Reading a conditional outline

The following example models the nine visible rows of the sample pipeline submission flow. It illustrates the synthetic test case.

| Rows | Visible actions | Estimated depth | Parent row |
|---|---|---|---|
| 1-3 | Set variable | 0 | None |
| 4 | Invoke web service | 0 | None |
| 5 | If | 0 | None |
| 6 | If | 1 | 5 |
| 7 | Display message | 2 | 6 |
| 8 | End | 1 | 5 |
| 9 | End | 0 | None |

The parser uses exact English If, Else if, Else and End titles after trimming and case folding. End closes the most recent If. A loop with its own End can mislead this parser. Check warnings for missing titles, unmatched boundaries, branches following Else, unclosed conditions and incomplete counts. An empty warning list cannot rule out hidden branches or localized labels.

### Inspect a control

Call `pad_get_accessibility_tree` using the selected hwnd. Use `pad_find_control` with an exact observed name or automation ID. Control type alone is insufficient. Require a unique visible match and pass its entire current ref object to `pad_inspect_control` or `pad_inspect_ui`. The server compares process identity, control path and runtime metadata. Do not construct references by hand.

| Result | Operator response |
|---|---|
| node_limit | Narrow the search to a pane or inspect a smaller subtree. |
| depth_limit | Begin a new subtree query at an observed descendant. |
| path_limit | The absolute reference path has reached 32 entries. Inspect manually if a deeper target is needed. |
| children_unavailable | Check window visibility and refresh the tree. |
| No match or several matches | Check collapsed panes, virtualized rows and localization. Never choose by position alone. |

## Preview a flow

Send the following arguments to `pad_create_flow_from_spec`. This example leaves both mutation controls off. The preview validates the input model and returns the planned action names. It does not check the live target or save anything.

```json
{
  "spec": {
    "name": "Demo",
    "save_draft": false,
    "actions": [
      {"action":"Set variable","parameters":{"variable":"TestValue","value":"Demo"}},
      {"action":"Get current date and time","parameters":{}},
      {"action":"Wait","parameters":{"seconds":"2"}},
      {"action":"Generate random number","parameters":{"minimum":"1","maximum":"10"}},
      {"action":"Display message","parameters":{"title":"Demo","message":"Finished","auto_close_seconds":"2"}}
    ]
  },
  "dry_run": true,
  "confirm": false
}
```

All parameters are strings. A plan accepts 1 to 20 actions. The default save_draft is true when omitted. Use the exact flow name, up to 80 printable characters without surrounding whitespace. No prefix is required.

| Adapter | Validation beyond the JSON schema |
|---|---|
| Set variable | variable begins with an ASCII letter, then letters, digits or underscores, maximum 64 characters. value is required. |
| Get current date and time | Uses native defaults. No parameters. |
| Wait | seconds must contain digits and represent 1 to 60. |
| Generate random number | Integer strings with 0 <= minimum < maximum <= 1000000. |
| Display message | title and message required. Optional auto_close_seconds accepts 1 to 60. Avoid blocking dialogs in execution tests. |

Text inputs use a restricted printable ASCII set and a 250-character limit. Multiline text, credentials and arbitrary keyboard expressions are outside scope.

## Supervised changes

Only work in an explicitly approved disposable designer. Verify its full title and the narrow local write prefix. Hold the intended window in the foreground. A preview is separate from permission to perform an operation. Consult the tool signature for confirmation flags. Never apply confirmation settings indiscriminately across calls.

- **Structured authoring.** The server creates a new flow or checks an existing_hwnd for the exact named, empty, single-subflow designer. It checks the count before each append. If a step fails, inspect last_verified_action_count, failed_action when present and the live designer. A partial plan is not rolled back. Do not resubmit it against a populated flow.
- **Single action.** Inspect the current count, preview `pad_add_action` with expected_count and verify the resulting action list and error count after any approved edit.
- **Generic UI changes.** `pad_apply_ui_change` requires a current connected target for actual changes. Activation requires an observable postcondition. A click alone proves nothing. Leave sensitive, blocked and ambiguous controls for manual handling.
- **Drafts.** A verified Save draft status is evidence of the visible status only. Check persistence after reopening separately. Never assume that checkpoint data can restore a lost flow.

## Discover native actions

The candidate catalog records visible pane observations. Select the actual pane, refresh it with `pad_refresh_action_catalog`, then search or list its categories. A dialog observation from `pad_get_action_schema` is limited to exposed controls.

The native library has a separate session cache. Category discovery and scanning can move the UI. Use approved windows and the required confirmations. List native categories, scan one to five observed category IDs per batch and search with pagination. Rescan after changing designers. Native action IDs and cloud connectors are distinct.

For an approved generic insertion, preview `pad_begin_discovered_action` with observed category and action IDs. Some actions insert immediately. Inspect the result before attempting a commit. For an open dialog, use exact observed automation IDs and names. Supported bindings are simple text, an exact choice or a toggle with on/off. An empty bindings list may accept native defaults. Cancel the pending dialog if uncertain. Cancellation cannot undo an action already inserted. Generic insertion does not qualify for automatic execution.

## Recovery and execution boundaries

Use `pad_get_recovery_state` before intervening. Console row discovery covers visible rows only. Reopening requires a unique exact name. Inspect pending dialogs and compare the expected title before recovery. Recovered dialogs never regain automatic execution eligibility.

Execution has a separate local opt-in. Keep eligible, semantically authored flows in their originating session. After restart, explicit reauthorization requires a protected checkpoint, matching PAD version and visible action fingerprint, plus eligibility checks. A fingerprint cannot attest to every hidden value. Restoration does not run the flow. Never run imported, manually altered or generic flows on this evidence.

Use `pad_get_execution_status` for current designer state. `pad_read_test_outputs` is limited to the known outputs TestValue, CurrentDateTime, RandomNumber and ButtonPressed. Treat missing controls during a run as uncertain. The Stop adapter has no live verification. Keep manual PAD controls available.

## Troubleshooting

| Signal | Response |
|---|---|
| MCP server seems idle | Stdio waits for protocol input. Check the client registration, current absolute path and project trust. |
| STALE_REF or FLOW_CHANGED | Reinspect the correct window and action count. Discard old references. |
| WRITE_DISABLED, INVALID_FLOW_NAME or NOT_CONNECTED | Review the target and approved scope. Stay read-only if the target is uncertain. |
| NOT_FOREGROUND or DIALOG_OPEN | Inspect the desktop manually. Resolve the visible modal before continuing. |
| BUSY or ABANDONED_LOCK | Check for another controlling process and inspect for partial changes. |
| TIMEOUT, QUARANTINED or POSTCONDITION_TIMEOUT | Inspect the actual UI before any further changes. Restart a quarantined server. Never replay a mutation on timeout. |
| PLAN_REQUIRES_EMPTY_FLOW | Confirm title, visible action count and subflow count. Preserve existing work. |
| Unclear run outcome | Verify actual outputs independently. Ready status alone cannot identify a run. |

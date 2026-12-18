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

All parameters are strings. A plan accepts 1 to 200 actions. The default save_draft is true when omitted. Use the exact flow name, up to 80 printable characters without surrounding whitespace. No prefix is required. An existing designer can resume a plan only when its visible sequence and every parameter match the current-session structured authoring prefix exactly.

| Adapter | Validation beyond the JSON schema |
|---|---|
| Set variable | variable begins with an ASCII letter, then letters, digits or underscores, maximum 64 characters. value is required. |
| Get current date and time | Uses native defaults. No parameters. |
| Wait | seconds must contain digits and represent 1 to 60. |
| Generate random number | Integer strings with 0 <= minimum < maximum <= 1000000. |
| Display message | title and message required. Optional auto_close_seconds accepts 1 to 60. Avoid blocking dialogs in execution tests. |

Native text values accept up to 16,384 Unicode characters, including paths, wildcards, PAD variables/expressions, quotes, multiline text and literal strings such as `{ENTER}`. NUL, unsupported control characters and unpaired surrogates are rejected. Values are literal ValuePattern assignments, not keyboard instructions. Passing validation does not mean PAD accepts a particular field value. Execution-eligible structured actions retain their stricter adapter and expression checks.

## Supervised changes

Only work in an explicitly approved disposable designer. Verify its full title and the narrow local write prefix. Hold the intended window in the foreground. A preview is separate from permission to perform an operation. Consult the tool signature for confirmation flags. Never apply confirmation settings indiscriminately across calls.

- **Structured authoring.** The server creates a new flow or verifies an exact same-session authored plan prefix on existing_hwnd. Dry runs return `verified_prefix_count` and only the remaining actions. Each prefix is rechecked before append and Save. If a step fails, inspect `last_verified_action_count`, `failed_action` when present and the live designer. A partial plan is not rolled back. Changed parameters, restored markers and generic native draft markers cannot prove a prefix.
- **Single action.** Inspect the current count, preview `pad_add_action` with expected_count and verify the resulting action list and error count after any approved edit.
- **Generic UI changes.** `pad_apply_ui_change` requires a current connected target for actual changes. Activation requires an observable postcondition. A click alone proves nothing. Leave sensitive, blocked and ambiguous controls for manual handling.
- **Native drafts.** Generic action evidence is process-local and draft-only. Save requires unchanged designer identity and action fingerprint, complete single-subflow inventory, zero visible PAD errors, no active dialog and an enabled Save draft control. PAD must report `Status: Saved draft`, with the action sequence unchanged afterward. No execution checkpoint is created, and persistence remains unverified until reopening.

## Discover native actions

The candidate catalog records visible pane observations. Select the actual pane, refresh it with `pad_refresh_action_catalog`, then search or list its categories. A dialog observation from `pad_get_action_schema` is limited to exposed controls.

The native library has a separate session cache. `pad_list_native_categories(confirm=false)` passively lists rendered categories without focus or search changes. Confirmed library navigation can focus and clear search, expand categories, and restore expansion states; it does not require flow-write authorization. Scans still require explicit confirmation, are bounded, and never insert actions. Rescan after changing designers.

For an approved generic insertion, `pad_begin_discovered_action` accepts an exact KB action ID, PAD automation ID or display name. A dry-run cache miss returns `scan_required` without UI interaction. Confirmed insertion scans the requested category, then requires a unique observed leaf matching the KB name and rechecks designer identity, flow sequence and errors. For an open dialog, bind only exact documented selectors and live controls. Text, choice, toggle and documented produced-variable controls are supported; output names must be simple variable identifiers. Cancellation cannot undo an action already inserted. Generic insertion never qualifies for automatic execution.

Example bindings for the observed **Get files in folder** dialog:

```json
[
  {"automation_id":"EditableTextBox","name":"Folder","operation":"text","value":"C:\\Temp"},
  {"automation_id":"EditableTextBox","name":"File filter","operation":"text","value":"*.xlsx"},
  {"automation_id":"BooleanArgumentTemplateToggleButton","name":"Include subfolders:","operation":"toggle","value":"on"}
]
```

An output variable can additionally be set with `automation_id:"ActionDialogVariableEditableTextBox"`, an empty live `name` for the KB placeholder `Produced variable (label not exposed)`, `operation:"text"` and a simple identifier value. Native field validation does not certify PAD acceptance; PAD remains authoritative.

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
| PLAN_EVIDENCE_UNAVAILABLE / PLAN_PARAMETERS_CHANGED | Require the complete original structured specification and the exact same-session parameter prefix; inspect and preserve any unrelated work. |
| Unclear run outcome | Verify actual outputs independently. Ready status alone cannot identify a run. |

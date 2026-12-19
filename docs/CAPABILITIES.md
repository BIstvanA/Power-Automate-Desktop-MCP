# Capability matrix

| Feature | Implementation status |
|---|---|
| PAD installation/process detection, console/designer connection | Implemented |
| UIA tree, exact selector search, stale references | Implemented |
| Scoped UI changes and screenshots | Experimental, opt-in |
| Flow creation and structured five-step authoring | Live-tested on PAD 2.75.152.26342 |
| Single-subflow action inventory and visible error validation | Live-tested |
| Console-visible flow reopening | Implemented; live read-only row discovery and dry run verified; actual reopen not yet live-tested |
| Native console My flows navigation | Implemented; select the verified PAD console Flows tab and verify MyFlowsListGrid; unit-tested; live Windows verification not yet claimed |
| Native action dialog inspection/recovery | Read-only inspection does not require write authorization; output edit support uses documented live controls; mocked only, live output assignment and modal recovery not verified |
| Native draft authoring and Save draft | Same-session identity and action fingerprint required; zero-error inventory, no open dialog, enabled Save draft, observed Saved draft status and unchanged sequence required; draft-only and no execution authority |
| Native Save draft persistence | PAD Saved draft status can be observed; durable persistence must be checked by reopening; new paths remain live-Windows-unverified |
| Protected semantic execution checkpoint + explicitly confirmed session restoration | Implemented and unit-tested with Windows DPAPI; end-to-end close/reopen/run not yet live verified. Defaults remain disabled. |
| Native execution | Run invoked and actual output values verified on a five-step flow; opt-in and same-session provenance required |
| Stop | Integrated; not live-tested |
| Native action discovery | 46 observed native categories, 448 action leaves across live batches; hidden/virtualized items and cloud connectors not certified |
| Generic native dialog insertion | On-demand KB-resolved leaf discovery; documented text/combo/toggle/output bindings and 16,384-character Unicode ValuePattern input; mocks only for new paths, PAD decides accepted field values |
| Native library navigation | Passive listing does not focus or alter controls; confirmed category scanning is separate from flow writes and never inserts actions |
| Resumable structured plans | Same-session exact parameter prefix only; current process and complete visible inventory required; appends only remaining steps and never runs |
| Full-catalog action intent resolution | Implemented for the bundled 619 indexed action records via `pad_resolve_actions`; ranked lexical discovery only, not execution authority |
| All action parameter schemas and autonomous arbitrary action authoring | Not verified; five semantic adapters only |
| Complex blocks, selector capture, subflows, native backup/restore, publish/import/export | Unsupported as semantic adapters |
| Durable execution IDs/logs/debugging | Unsupported |

See LIVE_TEST_20261215.md for actual evidence. Never interpret observed UI leaves as verified action schemas or runtime coverage. Default configuration is read-only and execution disabled. Local write rules stay in force. New authoring features have mocked regression coverage only; live Windows verification remains pending.

### Authoring evidence levels

Read-only inspection cannot mutate PAD. Confirmed library navigation can focus,
clear search and expand categories but cannot insert actions. Native draft
authoring is supervised and process-local; its verified Save draft operation
does not create an execution checkpoint. Structured semantic authoring remains
eligible only when the supported adapters and current-session parameter
evidence pass semantic checks. `passes_semantic_checks` remains separate from
`native_draft_save_available`; neither a native draft nor a visible Saved draft
status certifies persistence or execution.

Adaptive compatibility uses live UIA checks across builds. pad_check_compatibility reports visible targets, not certification. Other builds have simulated coverage only.

`pad_show_my_flows(confirm=true)` navigates the verified native `PAD.Console.Host.exe`
console to its `FlowsTab` and verifies `MyFlowsListGrid` visibility. It does not open
a flow or modify flow content. The call requires confirmation and rejects a changed
console HWND, PID or process creation time. Live grid/virtualization coverage may vary
by PAD build and console state.

## read-only diagnostics

- Call pad_tool_inventory() to compare tool effects with current flags. Set
  include_schemas=true for input schemas. Classifications never grant permission.
- Call pad_inspect_flow(hwnd) with a designer handle from pad_list_windows.
  Indentation estimates English If/Else if/Else/End nesting from visible labels.
  Review warnings and visible counts. Localized labels, other blocks and hidden rows
  can defeat the estimate. Action titles may contain user data. Do not log them.
- pad_get_accessibility_tree now reports effective limits and reasons for partial
  results. Hidden or virtualized entries may still be missing.
- Synthetic coverage only for the outline. No new execution privileges or adapters.
  Restart the source server or open the Windows package after setup.


## Offline action reference

Use pad_kb_search with a query such as "Launch Excel". Pass the returned action_id to pad_kb_get_action for observed fields and limitations. Both tools work without opening PAD. Results describe observations only and confer no execution permissions.

The knowledge_base field in pad_get_capabilities reports availability and counts. Use pad_kb_search with kind set to actions, selectors or syntax. Structured plans check parameter constraints and variable references. Save and Run require matching semantic evidence. A changed build can invalidate previous checkpoint eligibility. Keep writes and execution disabled until specifically authorized.

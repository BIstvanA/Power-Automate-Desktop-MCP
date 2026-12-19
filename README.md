# Power Automate Desktop MCP

Inspect, plan and build desktop flows through the Windows Power Automate Desktop
(PAD) designer. The Python server uses the official MCP SDK over stdio and
Windows UI Automation. Its Codex registration key is `power_automate_mcp`.

**Current source:** 58 MCP tools · 8 Intelligence handlers · 619 catalog records · 174 tests passed locally on Windows.

## What works today

| Capability | Evidence and limits |
|---|---|
| Planning | Eight deterministic handlers analyze requests, discover actions, validate dependencies and propose authoring steps. Natural-language rules focus on files and folders. |
| Native authoring | A [12-row disposable draft](docs/LIVE_NESTED_DRAFT.md) on PAD 2.75.152.26342 included an If inside a Loop, text transformations and hashing. PAD reported zero errors. The full visible row fingerprint matched after closing and reopening. This flow was never run. |
| Semantic execution | A [separate five-action Windows test](docs/LIVE_TEST_20261215.md) verified Set variable, Get current date and time, Wait, Generate random number and Display message together with four observed outputs. Execution requires separate authorization. |
| Still in development | General block compilation, subflow authoring, automatic repairs, restorable backups and durable run tracking. See the [capability matrix](docs/CAPABILITIES.md) and [roadmap](docs/NEXT.md). |

## Quick start from source

Use source mode for the tools documented here. The checked-in Windows executable
has a separate build history and has not been verified against this inventory.

On Windows, install Power Automate Desktop and Codex, clone this repository, then open PowerShell in the cloned folder and run:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
```

The master setup script finds Python 3.11 or newer (or installs Python 3.12 with `winget` if available), creates `.venv`, installs dependencies, creates your local settings from safe defaults, writes MCP configuration for both Codex (`.codex/config.toml`) and VS Code Copilot (`.mcp.json`), checks PAD detection, and runs the test suite. Python installation may require closing and reopening PowerShell before rerunning setup.

For VS Code, open the cloned repository folder. In Copilot Chat choose the Copilot agent; review and approve `powerAutomateMcp` when prompted. Use **MCP: List Servers** from the Command Palette to check that it started. Run setup in your own checkout to regenerate the machine-specific paths in `.mcp.json` before approving the server. For Codex, trust the folder if prompted and restart Codex.

To also build a separate portable executable package, run `.\setup.ps1 -BuildPortable`. To configure Codex to use the checked-in executable release instead of Python source, run `.\setup.ps1 -Mode Portable`; the release package already includes its bundled runtime, so no separate Python install is needed. The source path is the default for cloned repositories.

Keep the checked-in Windows package intact. The optional portable build writes only under the ignored `portable/` directory. Safe defaults keep UI writes, execution, screenshots and catalog persistence disabled.

For source development without the master script, `install.ps1` remains available. Build a separate portable package with `build-portable.ps1`.

### Verify the connection

1. Open PAD and restart your MCP client after setup or source changes.
2. Call `pad_health_check()` and `pad_tool_inventory()`. Pass `include_schemas=true` to see MCP arguments. Use `pad_get_capabilities()` to check the running server's settings and knowledge base.
3. Call `pad_list_windows()`, select the intended handle, then call `pad_connect(hwnd=...)` and `pad_get_status()`. Console and designer handles differ.
4. For a read-only first task, ask the client to list the visible actions and error count in an open designer using `pad_inspect_flow`.

If a native operation times out, inspect PAD before restarting the quarantined
server. A timed-out operation may have completed. Recheck the window and flow
before retrying. Source persistence calls allow at least 75 seconds by default.
Set the client timeout above the server budget.

## Windows release package

Use [`releases/PowerAutomateMCP`](releases/PowerAutomateMCP). Keep the entire folder together; `PowerAutomateMCP.exe` depends on `_internal`, `config`, and `PAD_KnowledgeBase` beside it.

Requirements are Windows, Power Automate Desktop and Codex. From PowerShell in the package folder, run:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\setup-portable.ps1
```

Then open that folder in Codex and trust it if prompted. Setup creates a location-specific `.codex/config.toml`. If you move the folder, run setup again. Use `Launch_PAD.bat` to start Power Automate Desktop.

The checked-in package configuration is read-only. UI writes and semantic execution are disabled, writable title prefixes are empty, and screenshots and catalog persistence are disabled. Keep these defaults unless you are working in an explicitly disposable PAD flow and have reviewed the safeguards.

## PAD knowledge base

The release includes `PAD_KnowledgeBase/` with interface observations, native action records, selectors, syntax references, schemas, indexes and validation evidence. Its observed environment is PAD **2.75.152.26342**.

The Phase 13 structural audit reports 619 unique native action IDs and 619 action records, 93 conditional parameter candidates, 398 selector candidates and 10 syntax concepts marked unverified. Structural checks passed. Conditional transitions, live selector uniqueness, syntax execution and portability on a second PC remain unverified. These counts describe the collected reference data; they are not a claim that every action or selector has been functionally tested.

Start with [`PAD_KnowledgeBase/00_project/AI_INSTRUCTIONS.md`](releases/PowerAutomateMCP/PAD_KnowledgeBase/00_project/AI_INSTRUCTIONS.md), [`PROJECT_STATE.json`](releases/PowerAutomateMCP/PAD_KnowledgeBase/00_project/PROJECT_STATE.json), [`PHASE_13_QUALITY_REPORT.md`](releases/PowerAutomateMCP/PAD_KnowledgeBase/09_validation/PHASE_13_QUALITY_REPORT.md) and [`PORTABILITY_STANDARD.md`](releases/PowerAutomateMCP/PAD_KnowledgeBase/01_environment/PORTABILITY_STANDARD.md).

## Repository layout

```text
config/default.json                           Safe backend defaults
pad_mcp/                                       Python MCP backend modules
server.py                                      MCP backend entry point
docs/backend/                                  Backend reference
pad_intelligence/                              Planning, scoped validation and skill handlers
tests/                                         Backend tests
releases/PowerAutomateMCP/                     Windows package and PAD knowledge base
```

## Build identity

The MCP handshake and pad_get_version report the same source hash. The build embeds this ID automatically. pad_mcp/compatibility.json records the separately tested PAD environment. Update it only with new live evidence.

## Offline action reference

See the [engineering baseline and roadmap](docs/architecture/ENGINEERING_BASELINE.md).
The source registry reads historical action records without changing the release.
Use `pad_kb_get_action(action_id=..., pad_version="2.75.152.26342")` with a KB ID
from search. Its `registry` field includes observed parameters, outputs, mappings,
conditional evidence and missing verification. A matching version only identifies
the recorded environment. Use `pad_author_catalog_action(action_id="Folder.GetFiles")`
for a read-only preview. Restart the source MCP after upgrading.

Use pad_kb_search with a query such as "Launch Excel". Pass the returned action_id to pad_kb_get_action for observed fields and limitations. Both tools work without opening PAD. Results describe observations only and confer no execution permissions.

The knowledge_base field in pad_get_capabilities reports availability and counts. Use pad_kb_search with kind set to actions, selectors or syntax. Structured plans check parameter constraints and variable references. Semantic execution requires matching evidence. Native drafts use a separate save check. A changed build can invalidate previous checkpoint eligibility. Keep writes and execution disabled until specifically authorized.

### Catalog coverage

Call `pad_list_authoring_actions(include_catalog=true, offset=0, limit=20)` to
page through the registry. The default call lists the five semantic adapters.

| Route | Records | How to use it |
|---|---:|---|
| Semantic | 5 | Use the structured adapter and its parameter checks. |
| Native draft | 396 | Inspect the live dialog. 295 candidates have at least one uniquely labeled, supported input. |
| Inspection required | 55 | Resolve missing dialog evidence before configuration. |
| Manual | 163 | Blocked records or connectors requiring manual handling. |

These routes describe available authoring paths. Required fields, defaults and
conditional behavior remain unknown wherever the observations lack evidence.

## Supervised authoring boundaries

The source [defaults](config/default.json) disable UI writes, screenshots,
catalog persistence and semantic execution. Setup preserves an existing
`config/local.json`. To authorize draft work in a disposable flow, enable
`ui_write_enabled` locally and set `writable_title_prefixes` to a narrow designer
title prefix such as `["Power Automate | MCP_Test_"]`. Restart the server.
Keep private settings out of Git. Read-only inspection needs no write prefix.

### Build and verify a disposable draft

1. Preview the action with `pad_author_catalog_action`. Inspect the live category ID using `pad_list_native_categories`.
2. Preview and confirm `pad_begin_discovered_action`. For supported nested placement, pass the one-based `before_end` index of the intended End row. Some actions insert immediately.
3. If a dialog opened, inspect it and preview the bindings. Confirm `pad_commit_discovered_action` or cancel the pending dialog. Check the resulting inventory and `pad_validate_flow`.
4. Preview and confirm `pad_save_flow`. Check `draft_status_verified`. A successful save alone leaves `persistence_verified` false.
5. For a saved `MCP_Test_` flow, preview `pad_verify_saved_draft(hwnd=..., expected_name=...)` in the same session. With explicit confirmation this closes the designer, reopens the exact visible console row and compares the visible inventory. Check `visible_persistence_verified` and use the returned handle. Execution authority is never restored by this check.


The backend separates read-only inspection, native library navigation, native
draft authoring, verified Save draft, structured semantic authoring and
execution eligibility. Library browsing can be passive, or explicitly
confirmed to navigate the action tree; neither mode edits a flow. Confirmed
native actions and documented dialog fields can be authored into a same-session
draft, including literal Windows/UNC paths, wildcards, Unicode, multiline
text, PAD variables and expressions. Native text is assigned through UI
Automation ValuePattern and verified by readback; it is never interpreted as
keyboard input.

Native drafts can be saved only after their same-session designer identity,
complete visible action sequence, single-subflow inventory and zero-error state
are rechecked. This draft-only evidence never grants execution eligibility and
does not prove durable persistence; verify persistence by reopening a disposable
flow separately. Structured authoring remains stricter and execution-eligible
only for its verified semantic adapters. Structured plans can resume only when
current-session parameter evidence exactly matches the complete requested plan
prefix. Default UI write and semantic execution settings remain disabled.

Example `pad_commit_discovered_action` bindings for the observed **Get files in
folder** dialog:

```json
[
  {"automation_id":"EditableTextBox","name":"Folder","operation":"text","value":"C:\\Temp"},
  {"automation_id":"EditableTextBox","name":"File filter","operation":"text","value":"*.xlsx"},
  {"automation_id":"BooleanArgumentTemplateToggleButton","name":"Include subfolders:","operation":"toggle","value":"on"}
]
```

The [Windows draft verification](docs/LIVE_NESTED_DRAFT.md) covers nested Loop
and If placement, native text bindings, saving and comparison after reopening.
Output editing and general block compilation require further verification.


## PAD Intelligence integration status

Source plans now include an eight-gate engineering review. Pass the returned
`plan.flow` to `pad_review_plan` for another review, optionally with the matching
designer handle. See [review examples and limits](docs/CAPABILITIES.md#engineering-review).

The source branch includes a read-only, per-operation planner. It accepts either natural-language file-operation intent supported by deterministic rules or typed RequestedOperation records supplied by an MCP client. Each operation is discovered independently against the offline Knowledge Base; unresolved operations remain in the graph instead of being silently dropped. The planner reports validation findings, authoring strategies and which runtime skill handlers actually ran.

The packaged core skill registry contains task analysis, action discovery, flow planning, flow validation, authoring strategy, native-inspection coordination, recovery advice and evidence reporting. These handlers coordinate planning only. They do not operate PAD UI directly.

The current deterministic natural-language decomposition is intentionally limited, with file and folder operations as the first supported domain. Structural loop steps are represented but are not claimed authorable by the current flat-action interface. The legacy semantic authoring bridge remains restricted to fully configured semantic-only plans and the existing PAD validator.


### Review a plan

Try `pad_intelligence_plan(request="Create a folder named Reports, then list Excel files and move them into Reports.")`.
Inspect `engineering_review` for separate planning, schema, dataflow, structure,
designer, persistence, runtime and acceptance results. An unobserved gate still
needs evidence. For explicitly mapped Loop and If nodes, `draft_sequence`
describes proposed insertion positions from an empty Main. The planner does
not apply the sequence. Review snapshots compare visible state within a session
and cannot restore a flow.

## MCP tool directory

These 58 names were checked against the running source server. Use
`pad_tool_inventory(include_schemas=true)` for the installed build's contracts.

| Area | Tools |
|---|---|
| Server and connection | `pad_health_check`, `pad_get_version`, `pad_get_installed_version`, `pad_get_capabilities`, `pad_tool_inventory`, `pad_list_windows`, `pad_get_active_window`, `pad_connect`, `pad_disconnect`, `pad_get_status`, `pad_check_compatibility` |
| Console and recovery | `pad_get_recovery_state`, `pad_show_my_flows`, `pad_list_console_flows`, `pad_reopen_flow` |
| UI inspection and editing | `pad_get_accessibility_tree`, `pad_find_control`, `pad_inspect_control`, `pad_inspect_ui`, `pad_observe_pane`, `pad_get_action_schema`, `pad_get_screen`, `pad_apply_ui_change` |
| Knowledge and discovery | `pad_kb_search`, `pad_kb_get_action`, `pad_resolve_actions`, `pad_refresh_action_catalog`, `pad_search_actions`, `pad_list_action_categories`, `pad_list_authoring_actions`, `pad_list_native_categories`, `pad_scan_action_library`, `pad_scan_native_action_batch`, `pad_search_native_actions` |
| Intelligence and review | `pad_intelligence_plan`, `pad_intelligence_skills`, `pad_review_plan`, `pad_intelligence_author_flow` |
| Flow authoring and validation | `pad_create_flow`, `pad_create_flow_from_spec`, `pad_add_action`, `pad_get_flow_metadata`, `pad_get_flow_actions`, `pad_inspect_flow`, `pad_validate_flow`, `pad_save_flow`, `pad_verify_saved_draft` |
| Native dialogs | `pad_author_catalog_action`, `pad_begin_discovered_action`, `pad_inspect_action_dialog`, `pad_recover_action_dialog`, `pad_commit_discovered_action`, `pad_cancel_discovered_action` |
| Execution and outputs | `pad_restore_execution_eligibility`, `pad_run_flow`, `pad_stop_flow`, `pad_get_execution_status`, `pad_read_test_outputs` |

## Development and verification

Run the regression suite from the repository root in PowerShell.

```powershell
.\.venv\Scripts\python.exe -m pytest -q -rs
```

The latest local Windows run passed 174 tests with PAD open. The suite includes
read-only live detection and UI tree inspection. Authoring and runtime evidence
are recorded separately in the Windows reports above. The Python wheel was
built and installed outside the checkout, where all eight packaged skill
manifests were discovered. The [CI workflow](.github/workflows/python-tests.yml)
runs Linux tests and a wheel smoke check. These checks do not certify the
PyInstaller executable or another PAD version.

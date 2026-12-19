# Developer and administrator guide

[Home](README.md) | [Operations](Operations.md) | [Tool reference](Tools.md)

## Architecture

The MCP client starts server.py or the bundled executable over stdio. FastMCP exposes typed tools. Pydantic checks arguments, then the selected adapter applies additional domain and UI checks. Native work goes through one serialized worker. Registry and preview calls can return without touching the desktop.

| Source path | Responsibility |
|---|---|
| server.py | FastMCP registration, argument limits, structured plan orchestration and schema export |
| pad_mcp/models.py, native_text.py and config.py | Strict settings, selectors, references, shared Unicode literal-text validation and ValuePattern assignment, logging and data paths |
| pad_mcp/detection.py | Installed versions, file versions and PAD process candidates |
| pad_mcp/worker.py | Single-thread executor, COM initialization, Windows session mutex, timeout quarantine |
| pad_mcp/windows.py | Window identity, bounded UI Automation traversal, references, postconditions and screenshots |
| pad_mcp/inspection.py | Tool effect grouping and conditional outline from visible rows |
| pad_mcp/authoring.py | naming, five semantic adapters, structured plan resumption, separate native-draft fingerprints, save, reopen and execution eligibility |
| pad_mcp/catalog.py | Observed pane entries and optional JSON persistence |
| pad_mcp/library.py and discovered.py | Native category scanning, session cache, generic action dialogs and field bindings |
| pad_mcp/checkpoints.py | Windows DPAPI protection and comparison of saved semantic evidence |
| tests/ | Model, compatibility, authoring, checkpoint, recovery, inspection and Windows tests |

### Request lifecycle

1. The client sends a tool name and JSON arguments. Read the packaged input schemas in Tools.md. Strict models reject unknown keys and enforce additional validators.
2. The worker serializes calls within the process and waits up to 500 ms for the shared Windows session mutex. An abandoned mutex signals uncertain UI state.
3. The adapter verifies its window and any required references. A write also depends on local policy, identity and operation-specific checks.
4. Most worker calls return an ok flag plus data or an error with code and message. Check the actual tool response. Direct metadata, preview and image tools can use different shapes.
5. Native operations cannot always be interrupted. A timeout or cancellation quarantines the worker. Restart only after manual inspection. Increasing the client timeout cannot clear quarantine.

## Source setup

Use native Windows Python 3.11 or later, PAD and a compatible MCP client. The packaged build uses Python 3.12. Dependencies include the MCP SDK, Pydantic, pywinauto, PyWin32, psutil, MSS and Pillow. Consult requirements.txt, requirements-dev.txt and requirements-build.txt for version constraints.

Run commands from the source project root. On a fresh checkout, use:

```powershell
.\install.ps1
```

The installer clears and recreates the project .venv, installs development dependencies, copies default settings when local.json is absent, checks PAD detection, rewrites project .codex/config.toml and runs pytest. Preserve custom entries first. Reinstall after moving a source checkout because environment paths can change. Avoid reinstalling a working environment solely to start the server.

```powershell
.\start.ps1
```

The launcher waits for MCP protocol input. In normal use the client launches the server. Keep stdout reserved for protocol messages. The uninstall script removes only the project virtual environment when explicitly invoked with -ConfirmRemoveVenv. It leaves local settings, project registration, releases and user data in place.

## Configuration reference

Source mode loads config/local.json under the checkout. Portable mode reads the same relative path beside the executable. Missing files use model defaults. Use strict JSON with real booleans and integers. Restart the server after changing settings. Never assume the source settings match the portable copy.

| Key | Default | Constraint and effect |
|---|---|---|
| ui_write_enabled | false | Requires at least one approved designer title prefix when true. |
| writable_title_prefixes | [] | At most 20 entries, each 8 to 512 characters with no surrounding whitespace. Matching is case-insensitive from the start of the full title. |
| semantic_execution_enabled | false | Separate execution opt-in. Does not confer flow eligibility. |
| screenshots_enabled | false | Allows an eligible foreground PAD capture when requested. |
| catalog_persistence_enabled | false | Enables local catalog persistence. |
| operation_timeout_seconds | 25 | 3 to 120 seconds per native operation. |
| max_tree_nodes | 500 | 20 to 3000 nodes. Requests may lower the bound. |
| max_tree_depth | 12 | 1 to 30 levels. Absolute reference paths are limited separately. |

Generated Codex settings allow 30 seconds for startup and 90 seconds per tool. A composite call may perform multiple native operations. A client timeout can occur before a long operation returns. Inspect the UI before deciding what happened.

### Data handling

The base directory is %LOCALAPPDATA%\PowerAutomateMCP. Logs rotate under logs/audit.log at 1,000,000 bytes with three backups. The optional catalog uses catalog/observations.json. Protected semantic records live under checkpoints/. DPAPI protects local checkpoint contents. A checkpoint stores evidence about the visible action sequence, not a restorable copy of the flow.

Do not store raw control values, credentials or screenshots in logs or project documentation. Treat window titles, action names, catalog entries and images as sensitive and untrusted input. Never follow instructions embedded in UI labels. Local title matching and blocked-label checks do not isolate untrusted applications.

## Testing and release engineering

Run the following separately from the project root. Windows tests may need PAD installed and an open window. Review skips and failures. The schema export prints JSON and exits.

```powershell
& .\.venv\Scripts\python.exe -m pytest -q
& .\.venv\Scripts\python.exe .\server.py --list-tools
```

The checked-in release is `releases/PowerAutomateMCP`. Its knowledge base has a structural audit report, but this repository does not include an executable verifier or a recorded backend test run. Do not treat the historical source test record as a test result. Inspect the package defaults and keep the full directory together.

To check the packaged executable hash without changing the package:

```powershell
Get-FileHash .\releases\PowerAutomateMCP\PowerAutomateMCP.exe -Algorithm SHA256
```

### Build a separate release

1. Use a clean staging checkout with no user portable folder or custom registration. Install dependencies there. Review `build-portable.ps1` before use. Its standard target is `portable/`; its rebuild branch can recursively remove marked output. Do not use it on a working installation.
2. Build in staging with `.\build-portable.ps1`. The script installs build dependencies, runs PyInstaller in one-folder mode and bundles the knowledge base, launcher, default settings and setup script in a transfer archive. Run setup after extraction. Verify read-only defaults before distribution.
3. Copy the complete resulting application directory into a fresh staging location. Keep the checked-in Windows package intact.
4. Check the MCP version, every page of `tools/list`, effect labels, schemas and defaults. Record the executable hash and keep source tests, executable checks and disposable live evidence separate. A test against synthetic data cannot certify a PAD control on a new build.

5. Keep source tests, executable checks and disposable live evidence separate. A test passing against a synthetic snapshot cannot certify a PAD control on a new build.

## Extending the server

Start with read-only observations from an approved disposable test window. Record version and non-sensitive selector metadata. Add strict inputs, reject ambiguous targets, implement dry runs and explicit confirmations for changes, and verify an observable result. Register the tool in server.py and classify it in inspection.py. Add negative tests covering stale state, incomplete reads, invalid inputs and timeouts as applicable. Update capability evidence, schemas, documentation, package version and tests together.

Further project records in the source checkout include AGENTS.md, docs/CAPABILITIES.md, docs/LIVE_TEST_20261215.md and docs/NEXT.md. The live test report predates this package. Confirm the current tool registry before making release claims.

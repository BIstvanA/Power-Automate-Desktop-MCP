# Power Automate MCP

This repository contains the Windows Power Automate Desktop MCP. It includes the Python MCP backend source and the validated Windows package with its PAD knowledge base.

Flow names need no special prefix. Use the exact name shown in Power Automate Desktop. The MCP registration key is power_automate_mcp.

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

## Backend source and development

The repository root contains `server.py`, `pad_mcp/`, tests, examples and build scripts. The backend reference is in [`docs/backend`](docs/backend).

### First-time setup after cloning

On Windows, install Power Automate Desktop and Codex, clone this repository, then open PowerShell in the cloned folder and run:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
```

The master setup script finds Python 3.11 or newer (or installs Python 3.12 with `winget` if available), creates `.venv`, installs dependencies, creates your local settings from safe defaults, writes MCP configuration for both Codex (`.codex/config.toml`) and VS Code Copilot (`.mcp.json`), checks PAD detection, and runs the test suite. Python installation may require closing and reopening PowerShell before rerunning setup.

For VS Code, open the cloned repository folder. In Copilot Chat choose the Copilot agent; review and approve `powerAutomateMcp` when prompted. Use **MCP: List Servers** from the Command Palette to check that it started. The workspace `.mcp.json` is committed so each clone can discover the server, but each user must review/approve it in VS Code. For Codex, trust the folder if prompted and restart Codex.

To also build a separate portable executable package, run `.\setup.ps1 -BuildPortable`. To configure Codex to use the checked-in executable release instead of Python source, run `.\setup.ps1 -Mode Portable`; the release package already includes its bundled runtime, so no separate Python install is needed. The source path is the default for cloned repositories.

Keep the checked-in Windows package intact. The optional portable build writes only under the ignored `portable/` directory. Safe defaults keep UI writes, execution, screenshots and catalog persistence disabled.

For source development without the master script, `install.ps1` remains available. Build a separate portable package with `build-portable.ps1`.

## Repository layout

```text
config/default.json                           Safe backend defaults
pad_mcp/                                       Python MCP backend modules
server.py                                      MCP backend entry point
docs/backend/                                  Backend reference
examples/                                      Example usage and configuration
tests/                                         Backend tests
releases/PowerAutomateMCP/                     Windows package and PAD knowledge base
```

## Build identity

The MCP handshake and pad_get_version report the same source hash. The build embeds this ID automatically. pad_mcp/compatibility.json records the separately tested PAD environment. Update it only with new live evidence.

## Offline action reference

Use pad_kb_search with a query such as "Launch Excel". Pass the returned action_id to pad_kb_get_action for observed fields and limitations. Both tools work without opening PAD. Results describe observations only and confer no execution permissions.

The knowledge_base field in pad_get_capabilities reports availability and counts. Use pad_kb_search with kind set to actions, selectors or syntax. Structured plans check parameter constraints and variable references. Save and Run require matching semantic evidence. A changed build can invalidate previous checkpoint eligibility. Keep writes and execution disabled until specifically authorized.

## Supervised authoring boundaries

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

Only mocked offline tests cover the added authoring paths in non-Windows
environments. Live Windows verification of ValuePattern assignment, generic
action insertion, output-variable editing, draft saving and resume behavior
remains pending; use an explicitly approved disposable flow.


## PAD Intelligence integration status

The source branch includes a read-only, per-operation planner. It accepts either natural-language file-operation intent supported by deterministic rules or typed RequestedOperation records supplied by an MCP client. Each operation is discovered independently against the offline Knowledge Base; unresolved operations remain in the graph instead of being silently dropped. The planner reports validation findings, authoring strategies and which runtime skill handlers actually ran.

The packaged core skill registry contains task analysis, action discovery, flow planning, flow validation, authoring strategy, native-inspection coordination, recovery advice and evidence reporting. These handlers coordinate planning only. They do not operate PAD UI directly.

The current deterministic natural-language decomposition is intentionally limited, with file and folder operations as the first supported domain. Structural loop steps are represented but are not claimed authorable by the current flat-action interface. The legacy semantic authoring bridge remains restricted to fully configured semantic-only plans and the existing PAD validator.

Packaging discovery includes all pad_intelligence packages and the packaged skill registry. GitHub Actions run 31 passed: 154 tests passed, 2 skipped; the wheel built and installed/imported from outside the checkout with all eight skill manifests discoverable. This does not verify the Windows PyInstaller executable or live PAD behavior.

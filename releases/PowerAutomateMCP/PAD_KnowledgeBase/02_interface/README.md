# Portable PAD interface knowledge — Phase 02

This directory contains observations about Power Automate Desktop itself, not the MCP tool registry. Historical version numbers in JSON and MD files identify where evidence was collected and are not minimum or exact runtime requirements.

## Entry points

- `INTERFACE_CATALOG.json`: deduplicated historical interface control candidates with parent hierarchy, UIA role, evidence, and version provenance.
- `SEMANTIC_NAVIGATION_INDEX.json`: human intent and synonyms mapped to candidate navigation steps. No steps execute automatically.
- `KEYBOARD_SHORTCUTS.json`: menu-observed keyboard accelerators; never assume tested behavior.
- `Resolve_Interface_Intent.ps1`: read-only current-session locator check. It evaluates actual enabled/visible state and required UI Automation pattern.
- `Test_On_New_PC.ps1`: read-only portability smoke test with dynamic environment discovery. It does not claim that a second computer was tested.
- `VALIDATE_ON_NEW_PC.md`: deployment/verification procedure.
- `Finalize_Phase02.py`: documentation build, deduplication, JSON Schema validation, local relocation simulation, and project checkpoint. This optional authoring tool requires Python 3 and the jsonschema package, but reading the finished knowledge base does not.
- `schemas/`: JSON Schema contracts. 
- `observations/`: preserved historical structured evidence, including historical versions. They are never executable selectors without runtime checks.
- `gap_inspections/`: targeted context-menu and Settings observations.
- `PHASE_02_REPORT.md`: completion status and known gaps.

## Runtime sequence

Discover current PAD installation and capability profile using `../01_environment/Discover_Environment.ps1` (with -NoWrite for read-only inspection). Search the semantic index for the intent, retrieve matching catalog records, and resolve unique UIA controls on the live window. Require enabled, visible and supported interaction pattern for an actionable candidate. If the version, language, UI state or selectors differ, perform targeted inspection and update affected records. Do not rediscover all UI controls automatically.

Example, from this directory:

    .\Resolve_Interface_Intent.ps1 -IntentId pad.console.open_flows
    .\Test_On_New_PC.ps1

Neither command navigates the UI or executes an action.

## Distribution

Copy portable knowledge documents, schemas and scripts. Exclude runtime cache, raw 10_evidence inspection logs, account or flow data. Historical versions in observations and catalog are provenance, not hardcoded requirements.

## Limits

Settings content was not accessible through the inspected UIA tree; the action-row context menu was not investigated on a populated flow. Real cross-computer validation cannot be certified without access to a second PC. The previously created isolated test flow was not executed.

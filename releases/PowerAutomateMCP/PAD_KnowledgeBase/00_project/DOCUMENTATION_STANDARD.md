# PAD Knowledge Base — Documentation Standard

## Naming

Use lowercase snake_case for new filenames and immutable dotted IDs for conceptual records. Retain the established uppercase filenames where they are already part of the documented framework. Use ISO 8601 UTC timestamps. Use relative paths inside the knowledge base.

## Evidence and quality

Each substantive record must identify its source, evidence references, observed application version where known, verification level and limitations. Markdown explains context, controls and tested procedures. JSON contains machine-readable IDs, locators, parameters, compatibility and verification metadata. Unknown values remain null or explicitly unresolved. Do not equate documented, inspected and verified.

## Verification levels

not_inspected, discovered, inspected, documented, tested, verified, partially_verified, blocked, outdated, deprecated.

## Portable automation policy

Never encode usernames, computer names, process IDs, window handles, display coordinates or an absolute installation path in permanent selectors. Detect dynamic values at session start. Observed versions are provenance, not runtime gates. Validate locale-sensitive names, uniqueness, visibility, enabled state and UIA patterns in the current window before using a control. When a PAD version changes, revalidate only affected records.

## JSON Schema

Phase 02 generated artifacts must validate against the contracts in 02_interface/schemas. The 02_interface/Finalize_Phase02.py authoring script checks JSON Schema compliance and cross-file references, performs a local relocation simulation, and reports unresolved limitations. More comprehensive action-level schemas are established by later phases.

## Safety

Do not modify production PAD flows, MCP source code or user settings during documentation discovery. Use authorized isolated test flows and synthetic data; never execute actions with external effects without express authorization. Preserve raw inspection evidence locally while distributing only sanitized observations.

## Mandatory reference

Read 01_environment/PORTABILITY_STANDARD.md before producing any new permanent knowledge record.

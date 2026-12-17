# PAD Knowledge Base — AI Operating Instructions

Document and operate Power Automate Desktop itself, not the current MCP tool list.

## Mandatory procedure

1. Read 01_environment/PORTABILITY_STANDARD.md and 01_environment/ENVIRONMENT_DISCOVERY.md.
2. Discover the current environment dynamically; do not treat PROJECT_STATE.pad_version or historical observed_version as a runtime requirement.
3. For interface navigation, search 11_index/INTERFACE_INTENT_INDEX.json and 02_interface/SEMANTIC_NAVIGATION_INDEX.json first.
4. Resolve the matching records from 02_interface/INTERFACE_CATALOG.json.
5. Before any authorized UI interaction, run the live selector checks (02_interface/Resolve_Interface_Intent.ps1 or equivalent). Confirm active PAD process/window, unique locator, ancestor scope, visibility, enabled state and UIA interaction pattern.
6. If a candidate does not match, inspect only the affected UI state or control. Never retry by guessing absolute coordinates or re-enumerating everything unnecessarily.
7. For PAD action-specific behavior, consult 03_actions and corresponding verification evidence when populated. Phase 02 UI controls alone are not PAD action configuration documentation.
8. Always distinguish discovered, inspected, documented, tested, verified, partially_verified, blocked, outdated and deprecated. Do not invent missing details.
9. Do not modify production flows. Use only a specifically authorized isolated sandbox; do not run automation actions or submit changes without authorization.
10. Never store secrets, account values, flow names or machine-specific identifiers in portable records. Treat 01_environment/runtime as a replaceable, local-only cache.
11. Stop at the authorized phase boundary, document limitations, and checkpoint progress.

## Version and language

An observed PAD version is historical provenance only. It must not be a fixed execution requirement, minimum supported version, or a reason to reject the whole knowledge base. For a different PAD version or locale, validate affected selectors, behavior and labels at runtime, retaining verified compatible knowledge.

## Phase 02 reference

02_interface/README.md explains the portable catalog and non-executing routing index. 02_interface/PHASE_02_REPORT.md and PHASE_02_CHECKPOINT.md record explicit unresolved gaps. Real second-PC testing remains outstanding.

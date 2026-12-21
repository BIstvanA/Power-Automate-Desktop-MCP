# Phase 03 — Complete accessible PAD action catalog

**Status:** Validated for the currently accessible Actions tree. Historical PAD version is metadata, not an execution requirement.

## Coverage

| Measure | Result |
|---|---:|
| Main categories | 64 |
| Subcategories | 27 |
| Total categories | 91 |
| Actions | 619 |
| Duplicate action IDs | 0 |
| Missing action descriptions | 1 |
| Independent scroll/virtualization sweeps | 2 |

Two independent 10%-interval UI Automation scroll sweeps returned exactly the same 619 action paths and 91 category paths. All category child counts and top-level totals reconcile. The first 535-action enumeration missed 84 actions because its view was virtualized. Those 84 are now included.

## Category totals

| Category | Direct and nested actions |
|---|---:|
| Standard approvals | 4 |
| Microsoft Dataverse | 11 |
| Excel Online (Business) | 15 |
| Microsoft Copilot Studio | 7 |
| Microsoft Forms | 2 |
| Office 365 Outlook | 24 |
| OneDrive for Business | 22 |
| OneNote (Business) | 9 |
| SharePoint | 24 |
| Microsoft Teams | 24 |
| Word Online (Business) | 2 |
| AWS | 15 |
| Access | 5 |
| Active Directory | 15 |
| Azure | 20 |
| Clipboard | 3 |
| CMD session | 5 |
| Compression | 2 |
| Cryptography | 8 |
| CyberArk | 1 |
| Database | 3 |
| Date time | 3 |
| Message boxes | 7 |
| Email | 3 |
| Excel | 41 |
| Exchange Server | 4 |
| FTP | 15 |
| File | 16 |
| Flow control | 14 |
| Folder | 10 |
| Google cognitive | 9 |
| IBM cognitive | 5 |
| LLM | 1 |
| AI Builder (Preview) | 6 |
| Conditionals | 6 |
| Loops | 5 |
| Run flow | 1 |
| Logging | 1 |
| Microsoft cognitive | 5 |
| Mouse and keyboard | 13 |
| OCR | 3 |
| Outlook | 7 |
| PGP Cryptography | 2 |
| PDF | 5 |
| Power Automate environment | 4 |
| Power Automate secret variables | 1 |
| Power Platform | 1 |
| PowerPoint | 10 |
| SAP automation | 11 |
| Scripting | 6 |
| Windows services | 6 |
| System | 8 |
| Terminal emulation | 8 |
| Testing | 3 |
| Text | 19 |
| Triggers | 1 |
| UI automation | 36 |
| Variables | 37 |
| HTTP | 3 |
| Browser automation | 24 |
| Word | 8 |
| Work queues | 7 |
| Workstation | 13 |
| XML | 10 |

## Limitations

- One action, **End**, exposes no HelpText description; recorded as null.
- Availability is observed as visible/enabled in the Actions tree, not tested as executable or licensed.
- Other PAD versions, installed components, accounts and locales may expose a different catalog.
- No action configuration dialogs were opened; no PAD action was executed.
- Real second-PC validation remains untested.

## Artifacts

- CATEGORY_CATALOG.json and ACTION_CATALOG.json are portable, version-independent historical records.
- schemas/ contains strict JSON Schema contracts.
- PHASE_03_VALIDATION_REPORT.json provides evidence and reconciliation results.
- Verify_Action_Coverage.ps1 repeats UIA enumeration without running actions.
- Runtime agents must discover the current installation and validate only the relevant action selectors.

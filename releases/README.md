# Power Automate MCP Windows package

This folder contains the Windows release package at `PowerAutomateMCP/`. Keep that entire directory together when copying or distributing it. The executable needs its neighboring `_internal` runtime, configuration and PAD knowledge base.

## Setup

Requirements: Windows, Power Automate Desktop and Codex. From PowerShell inside `PowerAutomateMCP`, run:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\setup-portable.ps1
```

This creates a local `.codex/config.toml` for the package's current path. If the folder moves, run setup again. Use `Launch_PAD.bat` to open Power Automate Desktop.

The checked-in `PowerAutomateMCP/config/local.json` uses read-only defaults. UI writes and semantic execution are disabled; the writable title list is empty.

## Included reference data

`PowerAutomateMCP/PAD_KnowledgeBase/` contains the PAD knowledge base and validation records. The project state identifies PAD 2.75.152.26342 as the observed environment. The structural report records 619 native action IDs and action records, 93 conditional parameter candidates and 398 selector candidates. It leaves conditional transitions, live selector uniqueness, syntax execution and second-PC portability unverified.

See `PowerAutomateMCP/PAD_KnowledgeBase/00_project/AI_INSTRUCTIONS.md`, `00_project/PROJECT_STATE.json`, `09_validation/PHASE_13_QUALITY_REPORT.md` and `01_environment/PORTABILITY_STANDARD.md` for evidence and limits.

Use pad_get_version to identify the running build.

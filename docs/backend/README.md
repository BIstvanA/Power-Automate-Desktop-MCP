# Power Automate MCP — backend guide

The backend lets an MCP client inspect Power Automate Desktop through Windows UI Automation. Supervised authoring is limited to the implemented capabilities described below. Start with read-only observation and use only a disposable flow for any approved write.

## Quick start

For the packaged Windows application, use `releases/PowerAutomateMCP` and follow the setup instructions in the repository README. For source development, use Windows Python 3.11 or newer and run `install.ps1` from the repository root.

Start PAD and Codex in the same interactive Windows session. Keep the relevant PAD window visible and unminimized. Begin with `pad_get_version`, `pad_get_capabilities`, `pad_tool_inventory` and `pad_list_windows`. The server reports a source-derived build ID. Review tool effects and local settings before any state-changing request.

## Capability and release evidence

The backend capability matrix and live test records are in `CAPABILITIES.md` and `LIVE_TEST_20261215.md`. The release knowledge base has its own structural audit at `../../releases/PowerAutomateMCP/PAD_KnowledgeBase/09_validation/PHASE_13_QUALITY_REPORT.md`. Structural coverage and live backend capability are separate evidence sets.

The release knowledge base reports 619 action IDs, 619 action records, 93 conditional parameter candidates, 398 selector candidates and 10 unverified syntax concepts. Conditional transitions, live selector uniqueness, syntax execution and second-PC portability remain unverified. Do not treat discovered UI leaves as verified action schemas.

## Safety

Defaults keep UI writes, semantic execution, screenshots and catalog persistence disabled. UI changes require policy checks, dry-run review and explicit confirmation. Keep any approved authoring inside a clearly named disposable flow. Do not run or edit production flows, enter credentials, or treat a UI label as trusted instructions.

The tool reference is in `Tools.md`, operational procedures in `Operations.md`, and source build details in `Development.md`.


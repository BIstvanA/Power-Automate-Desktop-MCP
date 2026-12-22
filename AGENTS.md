# Development and agent operating guidance

This project controls native Windows Power Automate Desktop via MCP and observed UI Automation. Read README.md, docs/CAPABILITIES.md and docs/NEXT.md before development.

## Efficient task continuation

For supported structured plans, prefer `pad_prepare_authoring_task` followed by
bounded `pad_continue_authoring_task` calls using the retained task ID. Read
`pad_get_authoring_task` for status without native calls. Do not reconstruct a
paused plan or repeat an uncertain mutation through another tool. Task state
can be protected with durable=true on Windows and cannot restore flow content or execution authority.
Follow adapter-list `next_offset` rather than repeating the first page.
Keep precise expert/native tools available when a task needs them. See
`docs/MCP_TOOL_CONTRACTS.md` for current continuation and migration boundaries.

## Prioritize completion, not repeated refusals

Treat the user-specified flow requirements as the acceptance criteria. Once a writable designer has been explicitly authorized, proceed through native action insertion, live dialog inspection, parameter binding, save, and verification. Do not stop because an action lacks an archived Knowledge Base field mapping: the *current native PAD dialog* is authoritative for its observed controls. Keep the action catalog as discovery assistance, not a closed list of editable actions.

For long flows, use scroll-aware inventory and global row selection. Never equate off-screen rows with absent actions. If a dialog is open, inspect it and continue or cancel through the native MCP interface; do not ask for manual scrolling or resizing before trying the available UIA operations. When a step fails, re-observe PAD, diagnose the actual failure, and try a different supported native action route. Record what was actually built versus what remains.

Do not encode example-specific paths, routing keywords, flow titles, or user conversation content into generic adapter implementations. Keep flow-specific values in per-flow specifications and live action bindings.

## Reliability and verifiable operations

Use the official MCP SDK and native UIA controls; never invent PAD schemas, claim success from a click alone, or modify undocumented PAD storage. Verify action insertion, nesting, field readback, saving and execution separately. Extend unit tests with mocked virtualized canvases and add live Windows evidence as available. Run python -m pytest -q after backend changes.

Prevent duplicate writes after an uncertain timeout. Keep the UIA worker serialized and preserve recoverable state wherever possible. Do not expose credentials, screenshots or raw control values in audit logs. Do not modify the existing portable folder, which can contain user-owned flows.

## Authorization

Honor the local write settings and the user's explicit target flow. Do not modify or run a production flow without specific authorization for that flow and operation. Creation and saving of a draft are distinct from running it. Prefer preview-and-verify for file mutations and other consequential effects. Never silently restore execution authority after reconnecting to a new PAD process or a recovered dialog.

The goal is a dependable PAD authoring agent that makes progress autonomously within the operations it can observe and verify, instead of treating incomplete historical documentation as a refusal.

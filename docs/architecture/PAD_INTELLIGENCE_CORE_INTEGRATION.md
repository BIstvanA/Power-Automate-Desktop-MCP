# PAD Intelligence core-engine integration

## Entry point

The MCP server exposes `pad_intelligence_plan` as a read-only planning tool.
It constructs a typed `TaskRequest`, calls the shared `PADOrchestrator`, and
returns a JSON-serializable `TaskPlan`.

Inputs:
- `request`: user objective (1-512 characters at the MCP boundary)
- `flow_name`: optional proposed flow name
- `pad_version`: optional observed PAD version context
- `execution_requested`: planning intent only; it does not authorize execution
- `operations`: optional typed RequestedOperation records with stable IDs, inputs, outputs, dependencies, constraints, conditions, risk and unresolved information
- `context`: caller-supplied task context, retained in the plan
- `candidate_limit`: 1-50 ranked candidates per operation

## Runtime path

`server.py` -> `PADOrchestrator.plan` -> `SkillRegistry.resolve` ->
`SkillDispatcher` (task-analyzer) -> per-operation `DiscoveryAgent` ->
`CapabilityRegistry` / `action_resolver` -> `FlowArchitectAgent` ->
`validate_flow` + `QualityRecoveryAgent` -> `BuilderAgent` ->
`TaskPlan` and task-state snapshot.

Each requested operation gets an independent catalogue query. The Knowledge
Base index/detail identity is checked before candidate use. Ranking is lexical,
not probability or semantic proof. Natural-language decomposition currently
covers a bounded set of file/folder operations; other tasks can be supplied as
typed RequestedOperation records. The deterministic recipe preserves bulk loop
operations as structural nodes rather than claiming the flat PAD action API can
author them.

## Safety boundary

This integration is deliberately planning-only. It does not call native PAD
authoring, save, run, stop, or modify a flow. It does not elevate catalogue
entries to verified schemas or execution-capable actions. Existing PAD MCP
authoring tools, UIA checks, KB guard, local write configuration, and execution
authorization remain the only route to native changes and execution.

The returned plan separates `ok`, `readiness`, validation findings and skill
lifecycle. Unresolved actions and missing candidates are retained as plan nodes
and warnings; invalid dependency graphs return structured plan errors. An
`ok: true` planning result does not mean the plan is authorable or executable.

## Verification status

GitHub Actions run 31 passed on 2026-12-19: 154 tests passed, 2 skipped;
wheel build succeeded; the wheel was installed into a clean virtual environment
and imported from outside the checkout; all eight packaged skill manifests
were discovered. The suite also imports the MCP server and checks registered
tool schemas. This is Linux source/wheel evidence, not Windows PAD evidence.
No PyInstaller frozen build or live PAD disposable-flow test has been performed.


## Supervised authoring bridge

The MCP server also exposes `pad_intelligence_author_flow`. It accepts a typed
intelligence `FlowSpec` and delegates only after the builder can map every step
to one of the five existing semantic adapters with an exact PAD automation ID,
the resolver's `verified_semantic_adapter` execution label, and complete
adapter parameters.

The bridge converts the plan to the native `pad_mcp.authoring.FlowSpec` and
calls the existing `pad_create_flow_from_spec` pipeline. Consequently, the
existing semantic Knowledge Base validation, dry-run preview, explicit
confirmation, exact-window identity checks, prefix revalidation, checkpoint
handling, and draft-save path remain in force. It does not call native UIA
authoring directly and never runs the flow.

Catalogue-only or partially documented actions are not coerced into the legacy
semantic FlowSpec. They are routed as `discovered_native` when their exact KB
identity and category are available, or retained as `draft_pending_inspection`
when information is incomplete. Native dialog insertion, inspection, documented
field binding and PAD save remain separate steps. Missing values are preserved
as unresolved plan information rather than fabricated.

Use `dry_run=true` first. For an actual supervised authoring attempt, the
caller must explicitly set `dry_run=false` and `confirm=true`, with local
write policy enabled. Existing execution eligibility is not granted by this
bridge, and no execution is performed.


## Progressive authoring strategies

The intelligence builder now resolves each step independently:

- `semantic_adapter`: exact display-name and PAD automation-ID match to one of the five existing verified adapters. Complete values are converted to the legacy structured API and still pass `pad_mcp.semantic.validate`.
- `discovered_native`: an exact KB action ID, automation ID and category are present. Continue through `pad_begin_discovered_action`, `pad_inspect_action_dialog` / returned live fields, and `pad_commit_discovered_action`. This workflow is draft-only and the existing binding checker still requires observed/documented fields.
- `draft_pending_inspection`: preserve the step and supplied values while reporting missing adapter parameters; do not generate values or treat it as natively inserted.
- `unsupported`: exact action identity is missing. The step remains in the plan with a reason; other steps are not discarded.

### Native tool handoff

The builder's `plan_authoring` result returns per-step strategy, exact identifiers, preserved parameter values, warnings and missing information. For discovered actions, use the action's exact KB `action_id` and category with the existing begin/inspect/commit tools. Dialog observation is not a schema: requiredness, types and defaults remain unknown unless separately evidenced. The existing `pad_save_flow` can save a matching native draft after PAD reports a clean visible inventory; that draft does not gain execution eligibility.

The legacy `pad_intelligence_author_flow` / `pad_create_flow_from_spec` path remains for fully configured semantic-only plans. Mixed or incomplete plans are not coerced into that restrictive legacy input; use progressive per-step handoff. No new semantic adapters are claimed in this change because the checked-in catalogue lacks sufficient verified field mappings and tests for the proposed categories.

## Multi-step planning scope

A deterministic recipe now recognizes the described create-folder / get-files / for-each / move-file pattern when corresponding catalogue candidates are present. It links the file-list output to the loop and the current-file output to the move step. It deliberately annotates loop-body/end-block authoring as a native structural limitation rather than claiming that a flat action list can create an executable loop. Other requests still return ranked discovery candidates for review rather than fabricating a full business process.


## Integration traceability (source branch)

| Requirement | Runtime path | Validation/evidence | Status |
|---|---|---|---|
| Package Intelligence modules | setuptools package discovery in pyproject.toml | GitHub Actions run 22: wheel build and outside-checkout import | Passed on Linux |
| Package skill resources | pad_intelligence/skill_assets/skills.json -> SkillRegistry | GitHub Actions run 22: eight manifests discovered from installed wheel | Passed on Linux |
| File intent preservation | PADOrchestrator -> task-analyzer -> FlowArchitectAgent.decompose | operation intent tests | Implemented for listed deterministic file patterns |
| Per-operation discovery | action-discovery handler -> DiscoveryAgent -> CapabilityRegistry -> action_resolver | fake discovery orchestration tests; KB identity checks | Implemented; live KB remains source-dependent |
| Typed dependency graph | RequestedOperation / FlowSpec -> validate_flow | graph validation tests | Partial; no complete variable/scope/block graph compiler |
| Skill execution lifecycle | PADOrchestrator -> SkillDispatcher registered handlers | skill dispatch and orchestration tests | Implemented for eight core coordination skills |
| Quality aggregation | flow-validator handler -> structural + quality report | orchestrator tests | Implemented for current checks; dataflow validation pending |
| Native inspection handoff | native-inspection-coordinator -> existing PAD MCP tools | tool contract and existing native tests | Coordinator reports handoff; not an automatic UI continuation |
| Supervised semantic authoring | pad_intelligence_author_flow -> pad_create_flow_from_spec -> semantic.validate | existing semantic/authoring tests | Existing five adapters only |
| Windows/portable runtime | build-portable.ps1 + PyInstaller data collection | Windows build and disposable-flow smoke test | Pending live Windows verification |


## Runtime architecture

```mermaid
flowchart TD
    MCP[MCP client] --> PLAN[pad_intelligence_plan]
    PLAN --> ORCH[PADOrchestrator]
    ORCH --> SKILLS[SkillRegistry + SkillDispatcher]
    SKILLS --> ANALYZE[task-analyzer]
    ANALYZE --> OPS[Stable RequestedOperation graph]
    OPS --> DISC[action-discovery per operation]
    DISC --> KB[KnowledgeBase + CapabilityRegistry]
    KB --> RES[Action resolver / identity evidence]
    RES --> ARCH[FlowArchitectAgent]
    ARCH --> VALID[Structural validator + QualityRecoveryAgent]
    VALID --> BUILDER[BuilderAgent per-step strategy]
    BUILDER --> REPORT[TaskPlan + readiness + evidence]
    BUILDER -. explicit handoff only .-> PAD[Existing PAD MCP tools]
    PAD --> NATIVE[Existing UIA worker / native dialog / semantic validator]
    NATIVE --> DRAFT[Supervised PAD draft save]
    DRAFT -. no automatic authorization .-> EXEC[Existing execution policy]
```

The Intelligence path does not call UIA directly. The dashed handoff is a
separate MCP operation requiring the existing PAD tool contracts. The task
state emitted by the current planner is an in-memory response snapshot, not a
durable continuation store. Recovery advice is conservative and does not retry
operations with uncertain side effects.

## Current limitations

- Only the five previously verified semantic adapters are supported as typed
  semantic authoring. No new adapter has been promoted.
- The natural-language decomposer covers a limited set of file/folder verbs;
  Excel, Outlook, PDF, browser and other domain workflows need explicit
  structured operations or further deterministic decomposers.
- Bulk file operations retain an unresolved loop node. Nested loops, conditions,
  resource scopes, variable dataflow, error blocks and cleanup obligations are
  not yet compiled to PAD native blocks.
- The native inspection coordinator reports the existing begin/inspect/commit
  tool sequence. It does not invoke UI tools automatically or persist an
  interactive continuation session.
- Task state and recovery history are returned in the plan only; durable task
  resumption and native checkpoint linkage are not implemented.
- Linux CI cannot validate Windows UIA, portable PyInstaller packaging or live
  PAD version compatibility.

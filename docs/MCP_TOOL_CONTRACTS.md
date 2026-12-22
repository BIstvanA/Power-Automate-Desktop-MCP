# Structured authoring task contracts

`pad_prepare_authoring_task(spec, existing_hwnd?)` validates a native FlowSpec,
retains a deep copy and returns task_id. Preparation never writes PAD. Exact
equivalent plans for the original target/session return the retained task.
The registry holds at most 64 tasks; only completed records are evicted.
Active and uncertain records cannot be evicted to bypass target reservations.

`pad_continue_authoring_task(task_id, confirm=false, max_actions=20)` advances
at most max_actions (1–200) through the existing authoring service. Explicit
confirmation and existing local authorization checks apply to every advance.
It appends only after native prefix checks. Paused tasks require no plan
resubmission. Completed tasks return the previous status without repeating writes.

`pad_get_authoring_task(task_id)` reads compact retained progress without UIA,
even when the worker is quarantined. `verified_actions` records the last verified
progress; it is not a fresh inspection or proof against subsequent external edits.
Revisions start at 1. Pass the current revision when continuing a revised task.

Routine phases are ready → building → paused/completed. Errors and cancellation
enter recovery_required and cannot be replayed automatically. Status includes
a primary next action and exact continuation arguments for ready/paused tasks.
Unknown IDs return TASK_NOT_FOUND; changed worker sessions return SESSION_CHANGED.
Concurrent advances are serialized. New plans for an unresolved target return
TARGET_RESERVED. These reservations apply to task APIs; legacy expert tools
retain their native precondition checks.

FlowSpec adds `verify_persistence=false`. When enabled, it requires save_draft
and an exact MCP_Test_ name, then invokes the existing close/reopen verifier.
`visible_persistence_verified` means the reopened visible fingerprint matched;
it does not certify every hidden parameter. Reopen never restores execution
provenance. No authoring task runs a flow.

Memory-only plans disappear on restart. Windows durable plans require reconciliation. The worker
session check is additional protection; native APIs still validate process,
target, title, prefix and local write policy. A task checkpoint cannot restore
flow content or transfer authorization across processes.

Adapter listing now defaults to 20 entries, sorted by name, and returns total,
offset, limit and next_offset. Clients previously depending on all adapters in
one response must follow pagination. All 200 entries remain discoverable.

For native verification, authorize a disposable flow explicitly, prepare a plan,
advance with max_actions=1, inspect status, continue, and request save/reopen via
verify_persistence. Verify UI fields separately and preserve observed evidence.
Do not treat the protocol test's fake native backend as live Windows evidence.


## Restart and recovery

Pass durable=true to pad_prepare_authoring_task on Windows. The default is false.
Protected plans contain parameters. Windows DPAPI binds them to the Windows user.
Files under %LOCALAPPDATA%/PowerAutomateMCP/authoring-tasks are replaced atomically.
Only completed records can expire when the 64 slots fill. Clients under the same
Windows account share the store. A stale writer must reload after a conflict.

Use pad_list_authoring_tasks to recover IDs. After restart call
pad_reconcile_authoring_task(task_id, confirm=true) before continuing. This checks
the build, original HWND, process creation time, PID, title, PAD version, complete
row digest and semantic plan. A successful match restores draft evidence only.
Hidden field changes cannot be ruled out by the visible fingerprint. After three
identical failures, pass evidence_changed=true only following a relevant change.
An interrupted append requires independent current-session parameter evidence.
Uncertain create, save and reopen operations remain blocked against replay.


## Mixed drafts and editing

Pass an explicit Intelligence flow with objective and steps as the spec of
pad_prepare_authoring_task. Use exact catalog identities, observed dialog labels,
parent_id and structural_kind. Begin with empty Main. The compiler rejects
unmapped declarations and expressions before writing. Each advance uses the
existing native editor and checks the resulting block order. Each block counts
as one step even when PAD generates an End row. Execution stays disabled.

Use pad_revise_authoring_task(task_id, revision, spec) to preview replacement
of the unbuilt suffix. Apply with dry_run=false. The target, plan type and
verified prefix must match. Continue with the returned revision and confirmation.

pad_discover_batch accepts up to 200 queries, preserves order and returns schemas
keyed by ID. PAD_MCP_PROFILE selects expert (default for existing clients),
professional, discovery or diagnostics at process startup. Discovery allows
confirmed library navigation. Diagnostics retains the inspection group.


Mixed draft compilation supports Else and Else if branches, loop exits and
continuations, Loop condition, and Switch with Case. Alternates share their
owning block's End row. Switch, Case and For each accept an expression as their
single observed operand. Supply explicit dialog fields for comparison predicates.
The task stops when PAD fails to verify the resulting placement or field binding.

Use pad_inspect_subflows to read visible tab names and the dropdown label.
The response covers rendered controls only. It cannot certify hidden subflows,
call targets, subflow creation, or complete multi-subflow persistence.


### Subflow creation and comparison dialogs

pad_create_subflow previews by default. Confirm the write to create a simple
name in the exact writable designer. The native count must match all rendered
tabs before creation, and the same tabs plus the requested name must be visible
afterward. A failed postcondition means the outcome is uncertain.

pad_bind_native_predicate takes exact live First operand, Operator and Second
operand bindings for an already pending If, Else if or Loop condition dialog.
It selects the exact operator label and reads back the values using the native
editor. pad_compile_conjunction lowers explicit AND comparisons into nested If blocks
for an unbound If with a true branch. Operators require an exact live combo label.
OR, NOT, false branches and automatic subflow calls remain open.
The original persistence verifier still requires a single subflow.
Use pad_save_reopen_subflows with confirmation on a disposable MCP_Test_ draft
to compare visible rows for every uniquely named rendered tab. Requires the
reported native tab and row counts to match the inventories. Reopen receipts
are session-local and carry no execution authority. A live disposable draft verified the round trip of two empty subflows.
Nonempty multi-subflow content remains pending live validation.

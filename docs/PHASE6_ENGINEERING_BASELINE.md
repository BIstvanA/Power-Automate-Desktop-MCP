# Phase 6 engineering baseline

## Checkout and scope

Local baseline: `main`, commit `1069198`, with substantial pre-existing tracked
and untracked development. All existing changes were retained. The nested
`PADmcpGithub/` copy and existing portable installation were not edited.
Configured origin is `BIstvanA/Power-Automate-Desktop-MCP`, rather than the
HellSales URL in the assignment. A read-only fetch observed remote main move
from `1069198` to `d4a38c4` by forced update. No merge/reset was performed.
The local `codex/pad-intelligence-independent` branch was also present.

Initial regression: **582 passed, 3 failed**, 13.33 seconds. All three failures
were the same missing `checkpoints.inspect` assignment in `semantic.existing`.

## Confirmed findings

| Finding | Implemented correction |
|---|---|
| Checkpoint proof accessed an undefined `check` variable | Restore exact name/version/visible-row checkpoint inspection before proof validation |
| Adapter listing accepted pagination but returned every adapter | Validate bounds, stable name order, slice and return continuation metadata |
| `plan_save` missed the longer persistence timeout | Explicit persistence category plus legacy operation-name compatibility |
| TaskState was only a per-request planning snapshot | Retained structured authoring tasks owned by PADOrchestrator |
| Resolver called every registered adapter execution-verified | Consult existing ADAPTER_MATURITY evidence |
| Variable references compared original casing against lowercase definitions | Normalize root references and check variable indexes |
| Wheel did not include required knowledge files | Include six read-only knowledge resources and installed-prefix lookup |
| Build identity omitted Intelligence changes | Include Intelligence Python sources and packaged skill manifest |

## Execution path

MCP SDK validates typed inputs → task preparation runs existing semantic
validation → controller retains an immutable copy → confirmed bounded advance
calls shared `_execute_flow_spec` → serialized Worker → existing Authoring
create/prefix checks/add/save → optional existing save/reopen verifier.
Status reads use retained state and remain available during worker quarantine.
No step grants execution permission.

Static knowledge already has bounded mtime/size cache invalidation. It was not
replaced with another cache or service. Full prefix verification remains intact;
no unmeasured incremental-verification optimization was introduced.

## Measurement boundary

Windows 11 build 26300, Python 3.12.5. Source inventory after changes: 62 tools,
200 registered adapters, five with historical native verification, 619 catalog
actions. The pre-change local source had 59 tools (documentation said 58).
See PHASE6_PERFORMANCE_REPORT.md for measured offline results.
Native latency, traversal counts, save/reopen timing, external model tokens and
live success rates were not measured. No target flow was authorized for native
mutation or execution by this source-code maintenance request.

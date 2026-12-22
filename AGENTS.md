# Development and client operating guidance

Use the simple MCP profile unless the task explicitly requires expert debugging.

1. Call `pad_plan` with the flow name and business operations or a natural-language request.
2. Resolve only explicitly requested missing business inputs.
3. Obtain draft authorization; call `pad_build(task_id, plan_revision, authorization_evidence)`.
4. Follow exactly the returned `next_action`.
5. Call `pad_status` or `pad_inspect(type="task")` for read-only progress.
6. Execute only separately through `pad_run`; a draft save is not execution.

Do not replan an unchanged blocked task, replay uncertain mutations, switch tools to evade
terminal states, discover repeatedly without new evidence, fabricate parameters, or claim
verified success without evidence.

## Development

Read `README.md`, `docs/CAPABILITIES.md`, `docs/NEXT.md`, and `docs/PHASE6_AUDIT.md`.
Keep native UIA access serialized. Verify insertion, parameter readback, nesting, save and
persistence separately. Never modify undocumented PAD storage or restore execution authority.
Run `python -m pytest -q` after backend changes. Live Windows evidence requires an explicitly
authorized disposable flow.

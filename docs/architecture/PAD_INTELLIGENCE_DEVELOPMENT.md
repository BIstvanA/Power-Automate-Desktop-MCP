# PAD Intelligence development, skills, tests and packaging

## Runtime skill lifecycle

The default registry is the packaged resource at
`pad_intelligence/skill_assets/skills.json`. It contains the eight core
coordination skill manifests and their instruction text. The registry validates
manifest contracts, dependency existence and dependency cycles. Instructions
are read lazily through `SkillRegistry.load_instructions`.

The orchestrator resolves requested core skills in deterministic dependency
order and registers Python handlers for:

- task-analyzer
- action-discovery
- flow-planner
- flow-validator
- authoring-strategy
- native-inspection-coordinator
- recovery-advisor
- evidence-reporter

`SkillDispatcher.run` reports a skill as invoked only when a registered
handler is called. A manifest by itself is not runtime implementation. Domain
skills must not be added until an actual handler and behavior tests exist.
Optional external skill roots can be passed explicitly to `SkillRegistry`;
they are not implicitly loaded by the production default.

## Adding a core skill

1. Add a manifest and instruction text to the packaged skills JSON.
2. Declare real dependencies using stable skill names.
3. Register a handler in `PADOrchestrator._register_handlers`.
4. Implement the behavior using existing PAD services or pure planning logic.
5. Add tests for manifest validation, missing dependencies, cycles, handler
   registration, invocation results and failure reporting.
6. Ensure the skill does not claim UI writes or execution authority it does not
   possess.
7. Update capability reporting only after tests demonstrate the runtime path.

## Test commands

From a source checkout with requirements installed:

```powershell
python -m pip install -r requirements.txt pytest build
python -m pytest -q
python -m build --wheel
```

The CI workflow runs the full pytest suite, builds a wheel, installs it into a
fresh virtual environment and imports the package from outside the repository.
The latest successful run recorded in the branch is 154 passed and 2 skipped.

## Package verification

`pyproject.toml` discovers `pad_mcp*` and `pad_intelligence*`, includes
`server.py` as a module, declares runtime dependencies and packages
`pad_intelligence/skill_assets/skills.json`. The portable PyInstaller command
collects the Intelligence submodules and data resources.

The Linux wheel smoke test does not verify a frozen Windows executable. On an
authorized Windows build machine, run:

```powershell
.\install.ps1
.\build-portable.ps1 -Rebuild
```

Then test the generated portable folder from a clean working directory and
verify the Knowledge Base is found through the existing portable discovery
path. Do not claim portable release capability until the frozen executable
imports Intelligence and reads the packaged skill resources.

## Live PAD verification

Live tests require Windows, an installed supported PAD build and explicit
authorization to use a disposable flow. Verify native action identity,
dialog inspection, observed control types, supported field binding, visible
PAD errors, draft save and reopen persistence. Do not use production flows,
credentials, undocumented PAD storage or inferred selectors. No live PAD test
is implied by the Linux CI result.

## Current limitations

The current task state is an in-memory plan response, not a durable continuation
store. Recovery recommendations do not automatically retry operations.
Structural loop nodes are preserved but nested PAD block authoring is not
implemented. The natural-language decomposer covers a bounded file/folder
operation set; other domains require typed RequestedOperation input and
further domain-specific planning support. The five existing semantic adapters
remain the only verified semantic authoring adapters.

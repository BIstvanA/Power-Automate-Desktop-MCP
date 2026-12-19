# PAD engineering baseline

Source baseline a7c1e8f. Local regression run before changes: 159 passed, one skipped.
The inventory has 56 MCP tools. Counts describe interfaces, not native capabilities.

| Path | Implementation and evidence | Gap |
|---|---|---|
| MCP → server.py → Worker → Windows | SDK stdio, serialized UIA, process identity, foreground checks, timeout quarantine | Timeout leaves native outcome uncertain. Inspect before recovery. |
| PADOrchestrator → eight deterministic handlers → FlowSpec | File intent rules, typed operations, lexical retrieval, dependency checks and draft handoff tested offline | A request for “list Excel files” omitted listing. Flat plans lack nested scope and durable continuation. |
| KnowledgeBase → CapabilityRegistry / semantic.catalog → catalog_authoring | 619 index/detail pairs. Five semantic, 396 draft candidates, 55 inspection, 163 manual. 295 draft candidates with mappable inputs | Category check differs between inspection and authoring. Conditional records are hypotheses. |
| NativeLibrary → DiscoveredAuthoring → Authoring | 448 leaves observed across 46 categories. Create new list inserted. Later disposable lab observations include provisional rows and field errors | Dialog visibility, selection, and a verified append do not prove configured behavior. |
| Save → checkpoints → execution | [Windows evidence](../LIVE_TEST_20261215.md) records a five-action draft and run with four outputs on 2.75.152.26342 | No verified durable reopen of that draft, rollback, Stop or cross-version certification. DPAPI proof cannot restore a flow. |
| Setup → setuptools / PyInstaller | CI runs pytest and imports an installed wheel with packaged skills outside checkout | Wheel import does not establish bundled KB availability or Windows EXE parity. Generated MCP paths are machine specific. |

## Target and ordered dependencies

1. Share an identity-checked, versioned registry between Intelligence lookup and draft binding. First milestone: enumerate every record, expose gaps and evidence, reject ambiguous inputs, compare version provenance and test without PAD.
2. Verify mappings in approved disposable designers before recording stronger evidence. Test Unicode, multiline, missing, optional and conditional inputs, live outputs, stale controls, modal cancellation and exact append.
3. Extend FlowSpec with nested blocks, scoped expressions and subflow dependencies. Keep planning, schema, dataflow and structure results independent. Require observed native insertion mechanisms before compiling blocks.
4. Coordinate build and continuation using explicit state, exact fingerprints and client consent. Verify designer, save/reopen, authorized runtime and acceptance independently. Test wrong versions and interrupted sessions.
5. Add supported backup and verified restore before destructive repair. Require a reviewed diff, rollback verification and redacted events. Track packaging and regression evidence separately from runtime evidence.

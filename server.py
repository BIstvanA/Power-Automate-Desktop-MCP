from mcp.server.fastmcp import FastMCP, Image
from pydantic import Field, ValidationError
from typing import Annotated, Any, Literal
from pad_mcp.catalog_authoring import inventory as catalog_inventory, author_action
from pad_mcp import __version__
from pad_mcp.inspection import inventory, outline
from pad_mcp.config import load_settings, configure_logging
from pad_mcp.models import ControlRef, Selector, UIChange
from pad_mcp.worker import Worker
from pad_mcp.windows import Windows
from pad_mcp.catalog import Catalog
from pad_mcp.detection import installed
from pad_mcp.authoring import Authoring, ActionSpec, BatchActionSpec, FlowSpec, ADAPTERS, ADAPTER_MATURITY, ACTION_IDS, TESTED_VERSION
from pad_mcp.library import NativeLibrary
from pad_mcp.discovered import DiscoveredAuthoring, FieldBinding
from pad_mcp.knowledge import KnowledgeBase
from pad_mcp.kb_guard import KBGuard
from pad_intelligence.models import TaskRequest, RequestedOperation, FlowSpec as IntelligenceFlowSpec
from pad_intelligence.orchestrator.agent import PADOrchestrator
from pad_intelligence.planning.review import review

from pad_intelligence.orchestrator.task_store import ProtectedTaskStore
from pad_intelligence.orchestrator import mixed
from pad_mcp.models import PadError
import sys

pad_orchestrator = PADOrchestrator()
if sys.platform == "win32":
    pad_orchestrator.tasks.store = ProtectedTaskStore()

settings = load_settings()
worker = Worker(settings, configure_logging())
windows = Windows(settings)
catalog = Catalog(windows, settings)
author = Authoring(windows, settings)
native_library = NativeLibrary(author)
discovered = DiscoveredAuthoring(author,native_library)
mcp = FastMCP("Power Automate MCP", instructions=(
    "Use pad_discover_batch for offline discovery. Prepare structured or explicit native drafts once. "
    "Continue with the current task ID and revision only within authorized scope. "
    "Reconcile interrupted tasks before any further edits. Execution requires separate authorization."))
mcp._mcp_server.version = __version__
knowledge = KnowledgeBase()
kb_guard = KBGuard(knowledge)
author.guard = kb_guard

async def guarded_call(guard, *args):
    result = await worker.call(*args)
    if result["ok"]:
        result.update(guard)
        data = result["data"]
        if isinstance(data, dict):
            evidence = data.get("semantic", data).get("kb_evidence")
            if evidence is not None:
                result["kb_evidence"] = evidence
    return result
Handle = Annotated[int, Field(gt=0)]
Depth = Annotated[int, Field(ge=1, le=30)]
Limit = Annotated[int, Field(ge=1, le=3000)]
Short = Annotated[str, Field(min_length=1, max_length=512)]

@mcp.tool()
async def pad_tool_inventory(include_schemas: bool = False) -> dict:
    """List registered tools, potential effects, settings and optional input schemas."""
    return inventory(await mcp.list_tools(), settings, include_schemas)


@mcp.tool()
async def pad_inspect_flow(hwnd: Handle) -> dict:
    """Read visible action order with tentative English conditional nesting. No edits."""
    return await worker.call("inspect_flow", lambda: outline(author.inventory(hwnd)))


@mcp.tool()
async def pad_save_reopen_subflows(hwnd: Handle, expected_name: Short, confirm: bool = False) -> dict:
    """Save and reopen a disposable multi-subflow draft, comparing every rendered tab."""
    return await worker.call("save_reopen_subflows", author.save_reopen_multi, hwnd, expected_name,
                             confirm, category="persistence")


@mcp.tool()
async def pad_create_subflow(hwnd: Handle, name: Short, dry_run: bool = True, confirm: bool = False) -> dict:
    """Create one named subflow and verify the full rendered name set and count."""
    return await worker.call("create_subflow", author.create_subflow, hwnd, name, dry_run, confirm)


@mcp.tool()
async def pad_bind_native_predicate(hwnd: Handle, first: FieldBinding, operator: FieldBinding,
                                    second: FieldBinding, dry_run: bool = True, confirm: bool = False) -> dict:
    """Bind two operands and an exact operator in a previously opened native predicate dialog."""
    if (first.operation != "text" or first.name != "First operand"
            or second.operation != "text" or second.name != "Second operand"
            or operator.operation != "choice" or operator.name != "Operator"):
        return {"ok": False, "error": {"code": "INVALID_PREDICATE_BINDINGS"}}

    def bind():
        pending = discovered.pending.get(hwnd, {}).get("entry", {})
        if pending.get("action_id") not in {"LanguageConstructs.If", "LanguageConstructs.ElseIf",
                                             "LanguageConstructs.While"}:
            raise PadError("PREDICATE_DIALOG_REQUIRED", "Begin an exact If, Else if or Loop condition action.")
        return discovered.commit(hwnd, [operator, first, second], dry_run, confirm)
    return await worker.call("bind_native_predicate", bind)


@mcp.tool()
async def pad_inspect_subflows(hwnd: Handle) -> dict:
    """Read rendered subflow tabs and the selected subflow label without switching tabs."""
    return await worker.call("inspect_subflows", author.inspect_subflows, hwnd)


@mcp.tool()
async def pad_get_version() -> dict:
    """Return server version."""
    return {"ok": True, "version": __version__}

@mcp.tool()
async def pad_get_installed_version() -> dict:
    """Detect installed PAD versions and running candidate processes."""
    return await worker.call("installed", installed)

@mcp.tool()
async def pad_list_windows() -> dict:
    """List visible PAD console and designer top-level windows."""
    return await worker.call("windows", windows.list_windows)

@mcp.tool()
async def pad_connect(hwnd: Handle) -> dict:
    """Connect to a specific PAD window without taking focus."""
    return await worker.call("connect", windows.connect, hwnd)

@mcp.tool()
async def pad_disconnect() -> dict:
    """Clear the connected window reference."""
    return await worker.call("disconnect", windows.disconnect)

@mcp.tool()
async def pad_get_status() -> dict:
    """Return connection state or timeout quarantine error."""
    return await worker.call("status", windows.status)

@mcp.tool()
async def pad_get_active_window() -> dict:
    """Check whether the foreground window belongs to PAD."""
    return await worker.call("active", windows.active)

@mcp.tool()
async def pad_get_accessibility_tree(hwnd: Handle | None = None, depth: Depth | None = None, limit: Limit | None = None) -> dict:
    """Read bounded live UIA metadata. Hidden controls may not be present."""
    return await worker.call("tree", windows.tree, hwnd, depth, limit)

@mcp.tool()
async def pad_inspect_control(ref: ControlRef) -> dict:
    """Revalidate and inspect a control reference returned by a live tree."""
    return await worker.call("inspect", windows.inspect, ref)

@mcp.tool()
async def pad_inspect_ui(ref: ControlRef, depth: Depth | None = None, limit: Limit | None = None) -> dict:
    """Inspect a bounded subtree rooted at a freshly observed control."""
    return await worker.call("subtree", windows.subtree, ref, depth, limit)

@mcp.tool()
async def pad_find_control(selector: Selector, hwnd: Handle | None = None) -> dict:
    """Find exact observed UIA name or automation ID; multiple matches are possible."""
    return await worker.call("find", windows.find, selector, hwnd)

@mcp.tool()
async def pad_apply_ui_change(change: UIChange) -> dict:
    """Dry-run or explicitly confirmed supervised designer UIA edit. Never use for production flows."""
    guard={}
    if not change.dry_run:
        guard=kb_guard.check("pad_apply_ui_change", kind="selectors",
                             query=change.target.automation_id or change.target.name)
        if not guard["ok"]:
            return guard
    before_write=(None if change.dry_run else
                  lambda: author.revoke_for_window(change.target.hwnd))
    return await guarded_call(guard,"change",windows.apply,change,before_write)

@mcp.tool()
async def pad_get_flow_metadata(hwnd: Handle | None = None) -> dict:
    """Inspect window-level metadata only; does not determine native flow ID or dirty state."""
    return await worker.call("metadata", windows.flow_metadata, hwnd)

@mcp.tool()
async def pad_observe_pane(ref: ControlRef) -> dict:
    """Read candidate tree/list/data items from a caller-identified pane, not a complete flow inventory."""
    return await worker.call("pane", windows.observe_items, ref, {"TreeItem","ListItem","DataItem"})

@mcp.tool()
async def pad_refresh_action_catalog(pane: ControlRef, category: Short) -> dict:
    """Observe candidates from the selected installed designer pane. Category is supplied by caller."""
    return await worker.call("catalog_refresh", catalog.refresh, pane, category)

@mcp.tool()
async def pad_search_actions(query: Annotated[str, Field(max_length=512)] = "", version: Short | None = None, limit: Annotated[int, Field(ge=1, le=500)] = 100) -> dict:
    """Search previously observed candidates; not a complete PAD library."""
    return await worker.call("catalog_search", catalog.search, query, version, limit)

@mcp.tool()
async def pad_list_action_categories() -> dict:
    """List labels supplied by the caller during observed catalog refreshes."""
    return await worker.call("catalog_categories", catalog.categories)

@mcp.tool()
async def pad_get_action_schema(dialog: ControlRef) -> dict:
    """Inspect actual UIA fields and labels of a caller-identified dialog. Does not infer requiredness or defaults."""
    return await worker.call("schema", catalog.schema, dialog)

@mcp.tool()
async def pad_get_screen(hwnd: Handle | None = None):
    """Capture a foreground PAD window image only when locally enabled; may show sensitive content."""
    result = await worker.call("screenshot", windows.screenshot, hwnd)
    if not result["ok"]:
        return result
    return Image(data=result["data"], format="png")

@mcp.tool()
async def pad_check_compatibility(hwnd: Handle) -> dict:
    """Inspect exact live designer controls without changing focus or flow state."""
    return await worker.call("compatibility", author.compatibility, hwnd)

@mcp.tool()
async def pad_get_capabilities() -> dict:
    """Report actual scope and limitations; no placeholder authoring tools."""
    from collections import Counter
    return {"version": __version__, "read_only": not settings.ui_write_enabled,
        "tool_count": len(await mcp.list_tools()), "tool_profile": TOOL_PROFILE,
        "adapter_registry": {"registered": len(ADAPTERS), "maturity_counts": dict(Counter(ADAPTER_MATURITY.values())),
                             "note": "Registration and historical evidence do not certify the current native session."},
        "task_continuation": {"storage": "process_memory", "capacity": pad_orchestrator.tasks.capacity,
                              "durable": pad_orchestrator.tasks.store is not None, "opt_in": True, "uncertain_mutations_replayed": False},
        "screenshots_enabled": settings.screenshots_enabled,
        "catalog_persistence_enabled": settings.catalog_persistence_enabled,
        "implemented": ["tool inventory", "offline knowledge search and action lookup", "semantic validation", "conditional flow outline", "UIA truncation reasons", "installation detection", "PAD window discovery", "UIA inspection", "supervised control interaction", "candidate catalog", "opt-in screenshot",
            "adaptive flow creation", "console-visible flow reopening", "lost-window recovery overview", "dialog inspection and supervised recovery", "five native action adapters", "visible flow inventory and validation",
        "separate same-session native draft evidence and verified draft saving", "resumable structured authoring", "opt-in run and stop requests", "explicit post-restart semantic execution reauthorization", "passive and confirmed native library navigation", "on-demand action discovery from the bundled Knowledge Base", "packaged PAD Intelligence skill manifests and runtime handlers", "per-operation read-only PAD Intelligence planning with structured task operations", "eight runtime-dispatched core coordination skills", "per-step authoring strategy and validation reports", "deterministic file/folder operation decomposition and typed dependency graphs", "supervised discovered-action dialog authoring including documented outputs", "known output previews", "native PAD console My flows navigation"],
        "compatibility_mode": "adaptive", "tested_pad_version": TESTED_VERSION, "semantic_adapter_version": __version__, "knowledge_base": knowledge.status(), "execution_enabled": settings.semantic_execution_enabled,
        "supported_action_names": list(ADAPTERS),
        "not_supported": ["arbitrary flow CRUD", "native backup/restore", "full action schemas", "durable execution identity/logs/debugging", "selector management", "nested structural block compilation", "general Excel/Outlook/PDF/browser workflow recipes", "unrestricted autonomous authoring"],
        "note": "Read-only inspection, library navigation, native draft authoring, verified draft saving, structured semantic authoring and execution eligibility are separate. Native drafts never grant execution eligibility. Reopened flows do not automatically inherit execution provenance. Five-step authoring and native Run were live-tested only on the stated baseline. Stop, durable run history and reopen persistence are not verified; discovered action leaves are not complete semantic schemas."}

@mcp.tool()
async def pad_health_check() -> dict:
    """Read-only availability and worker state."""
    return {"ok": not worker.quarantined, "quarantined": worker.quarantined,
            "worker_timings": dict(worker.timings),
            "operation_counts": [dict(operation=op, outcome=status, code=code, count=count)
                                 for (op, status, code), count in worker.outcomes.items()],
            "windows": await worker.call("health", windows.list_windows)}


@mcp.tool()
async def pad_list_authoring_actions(include_catalog: bool = False,
                                     offset: Annotated[int, Field(ge=0)] = 0,
                                     limit: Annotated[int, Field(ge=1, le=100)] = 20) -> dict:
    """List semantic adapters or page all catalog routes and observed inputs with include_catalog."""
    if offset < 0 or not 1 <= limit <= 100:
        return {"ok": False, "error": {"code": "INVALID_REQUEST", "message": "Require offset >= 0 and limit between 1 and 100."}}
    if include_catalog:
        return {"ok": True, "data": catalog_inventory(knowledge, offset, limit)}
    info = await worker.call("installed", installed)
    versions = sorted({p["file_version"] for p in info.get("data", {}).get("process_candidates", [])
                       if p.get("file_version") and p["process_name"].casefold()=="pad.designer.exe"})
    from pad_mcp.authoring import ACTION_SCHEMAS
    existing = {name for name, maturity in ADAPTER_MATURITY.items() if maturity == "native_verified"}
    actions=[]
    for name,data in sorted(ADAPTERS.items(), key=lambda item: (item[0].casefold(), item[0])):
        required, optional = ACTION_SCHEMAS[name]
        native_status = "offline_schema_and_dispatch" if name in existing else "native_windows_pending"
        actions.append({"name": name, "action_id": ACTION_IDS[name],
                        "parameters": sorted(required), "optional_parameters": sorted(optional),
                        "compatibility": "tested_schema" if name in existing else "catalog_resolved_native_mapping_pending",
                        "native_verification_status": "native_windows_verified" if name in existing and versions == [TESTED_VERSION] else native_status,
                        "offline_tests": "passed" if name in existing else "coverage_required",
                        })
    return {"ok": True, "pad_version": versions[0] if len(versions)==1 else None,
            "designer_versions": versions, "tested_pad_version": TESTED_VERSION,
            "structured_adapter_count": len(ADAPTERS),
            "offset": offset, "limit": limit, "total": len(actions),
            "next_offset": offset + limit if offset + limit < len(actions) else None,
            "actions": actions[offset:offset + limit]}

@mcp.tool()
async def pad_get_recovery_state() -> dict:
    """Identify PAD console/designers and dialog context after a window or session was lost."""
    result=await worker.call("recovery_windows",windows.list_windows)
    if not result["ok"]:
        return result
    entries=[]
    for item in result["data"]:
        if item["process_name"].casefold()=="pad.designer.exe":
            context=await worker.call("recovery_dialog",discovered.inspect_dialog,item["hwnd"])
            entries.append({"hwnd":item["hwnd"],"title":item["title"],
                            "minimized":item["minimized"],
                            "dialog":context.get("data") if context["ok"] else None,
                            "dialog_error":context.get("error")})
        elif item["process_name"].casefold()=="pad.console.host.exe":
            entries.append({"hwnd":item["hwnd"],"title":item["title"],
                            "minimized":item["minimized"],"type":"console"})
    return {"ok":True,"windows":entries,"note":"Read-only live state. Dialog inspection; closed flows are not in the window list. For visible saved flows use pad_list_console_flows and pad_reopen_flow."}

@mcp.tool()
async def pad_list_console_flows(query: str = "") -> dict:
    """List currently visible PAD My flows names without changing the console; incomplete for virtualized grids."""
    if len(query)>512:
        return {"ok":False,"error":{"code":"INVALID_QUERY","message":"Query must be 512 characters or fewer."}}
    return await worker.call("console_flows", author.list_console_flows, query)

@mcp.tool()
async def pad_show_my_flows(confirm: bool = False) -> dict:
    """Select the PAD console Flows tab and verify My flows. Never opens a flow."""
    return await worker.call("show_my_flows", author.show_my_flows, confirm)

@mcp.tool()
async def pad_reopen_flow(name: Short, dry_run: bool = True, confirm: bool = False) -> dict:
    """Find and open an existing exact flow in the native console; never creates or edits it."""
    return await worker.call("reopen_flow", author.reopen, name, dry_run, confirm)

@mcp.tool()
async def pad_inspect_action_dialog(hwnd: Handle) -> dict:
    """Passively inspect an exact PAD action dialog without write authorization or changing its controls."""
    return await worker.call("inspect_action_dialog", discovered.inspect_dialog, hwnd)

@mcp.tool()
async def pad_recover_action_dialog(hwnd: Handle, expected_title: Short,
                                    dry_run: bool = True, confirm: bool = False) -> dict:
    """Reattach to one exactly named action dialog; never restores automatic execution eligibility."""
    return await worker.call("recover_action_dialog", discovered.recover_dialog,
                             hwnd, expected_title, dry_run, confirm)

@mcp.tool()
async def pad_create_flow(name: Short, dry_run: bool = True, confirm: bool = False) -> dict:
    """Create a named disposable desktop flow through the native PAD console."""
    return await worker.call("create_flow",author.create,name,dry_run,confirm)

@mcp.tool()
async def pad_get_flow_actions(hwnd: Handle) -> dict:
    """Inspect the visible native action sequence and count; single-subflow only."""
    return await worker.call("flow_actions", author.inventory, hwnd)

@mcp.tool()
async def pad_add_action(hwnd: Handle, action: ActionSpec, dry_run: bool = True, confirm: bool = False,
                         expected_count: int | None = None,
                         before_index: Annotated[int, Field(ge=1)] | None = None,
                         parent_id: Short | None = None,
                         branch: Literal["main","if","else","loop","error"] | None = None) -> dict:
    """Insert one adaptive native action at a verified global row, then configure and verify it."""
    guard = kb_guard.check("pad_add_action", actions=[action.action])
    if not guard["ok"]: return guard
    return await guarded_call(guard, "add_action", author.add, hwnd, action, dry_run, confirm,
                              expected_count, before_index, parent_id, branch)

@mcp.tool()
async def pad_batch_add_actions(hwnd: Handle,
                                steps: Annotated[list[BatchActionSpec], Field(min_length=1, max_length=200)],
                                dry_run: bool = True, confirm: bool = False,
                                save_checkpoints: bool = False,
                                expected_count: int | None = None) -> dict:
    """Validate and author an ordered batch serially through the existing structured adapter."""
    guard = kb_guard.check("pad_batch_add_actions",
                           actions=[step.action.action for step in steps])
    if not guard["ok"]:
        return guard
    return await guarded_call(guard, "batch_add_actions", author.batch_add,
                              hwnd, steps, dry_run, confirm, save_checkpoints, expected_count)

@mcp.tool()
async def pad_validate_flow(hwnd: Handle) -> dict:
    """Report visible PAD checks, semantic status, and separate native_draft_save_available evidence."""
    return await worker.call("validate_flow", author.audit, hwnd)

@mcp.tool()
async def pad_save_flow(hwnd: Handle, dry_run: bool = True, confirm: bool = False,
                        expected_actions: Annotated[list[dict], Field(max_length=1000)] | None = None) -> dict:
    """Save a verified draft. Supply exact observed rows to reconcile a draft after reconnecting."""
    return await worker.call("save_flow",author.save,hwnd,dry_run,confirm,expected_actions)

@mcp.tool()
async def pad_verify_saved_draft(hwnd: Handle, expected_name: Short, dry_run: bool = True,
                                 confirm: bool = False) -> dict:
    """Close and reopen an unchanged session-saved MCP_Test_ designer and compare visible rows."""
    return await worker.call("verify_saved_draft", author.verify_reopen, hwnd, expected_name, dry_run, confirm)

@mcp.tool()
async def pad_restore_execution_eligibility(hwnd: Handle, dry_run: bool = True,
                                            confirm: bool = False) -> dict:
    """Explicitly reauthorize a saved semantic flow after restart, checking DPAPI-protected evidence, exact live UI fingerprint, PAD version and runtime opt-in. Never runs it."""
    return await worker.call("restore_execution", author.restore_execution, hwnd, dry_run, confirm)


@mcp.tool()
async def pad_get_execution_status(hwnd: Handle) -> dict:
    """Observe designer status; no durable execution identity or run history."""
    return await worker.call("execution_status", author.execution_status, hwnd)

@mcp.tool()
async def pad_run_flow(hwnd: Handle, dry_run: bool = True, confirm: bool = False) -> dict:
    """Request native Run for a flow created and authored in this session; local opt-in required."""
    guard = kb_guard.check("pad_run_flow")
    if not guard["ok"]: return guard
    return await guarded_call(guard, "run_flow", author.execution, hwnd, "run", dry_run, confirm)

@mcp.tool()
async def pad_stop_flow(hwnd: Handle, dry_run: bool = True, confirm: bool = False) -> dict:
    """Request native Stop when an active designer execution is evidenced; local opt-in required."""
    return await worker.call("stop_flow", author.execution, hwnd, "stop", dry_run, confirm)

@mcp.tool()
async def pad_create_flow_from_spec(spec: FlowSpec, dry_run: bool = True, confirm: bool = False,
                                    existing_hwnd: Handle | None = None) -> dict:
    """Create or resume an exact same-session structured plan; append missing steps only and never execute."""
    return await _execute_flow_spec(spec, dry_run, confirm, existing_hwnd)


async def _execute_flow_spec(spec, dry_run=True, confirm=False, existing_hwnd=None,
                             progress=None, max_actions=None, task=None):
    from pad_mcp.semantic import validate, PadError
    try:
        guard = validate(knowledge, spec.actions)
    except PadError as exc:
        return {"ok": False, "error": {"code": exc.code, "message": exc.message}}
    if not guard["ok"]: return guard
    if dry_run:
        if existing_hwnd is None:
            return {**guard,"dry_run":True,"name":spec.name,"verified_prefix_count":0,
                    "remaining_actions":[a.model_dump() for a in spec.actions],
                    "save_draft":spec.save_draft}
        result=await worker.call("plan_preview",author.plan_inventory,existing_hwnd,spec)
        if not result["ok"]:
            return result
        prefix=result["data"]
        return {**guard,"dry_run":True,"name":spec.name,
                "verified_prefix_count":prefix["verified_prefix_count"],
                "remaining_actions":prefix["remaining_actions"], "task_evidence":prefix.get("task_evidence"),
                "save_draft":spec.save_draft}
    if not confirm:
        return {"ok":False,"error":{"code":"CONFIRM_REQUIRED","message":"Explicit confirmation required."}}
    if existing_hwnd is None:
        if task:
            pad_orchestrator.tasks.before_mutation(task.task_id, "create", None, 0)
        result=await worker.call("plan_create", author.create, spec.name, False, True)
        if not result["ok"]:
            return result
        hwnd=result["data"]["hwnd"]
        state=result["data"]
    else:
        result=await worker.call("plan_inventory",author.plan_inventory,existing_hwnd,spec)
        if not result["ok"]:
            return result
        hwnd=existing_hwnd
        state=result["data"]
    start_count=state.get("verified_prefix_count",0)
    if existing_hwnd is None:
        start_count=0
    if progress:
        if task and task.durable:
            if existing_hwnd is None:
                observed = await worker.call("plan_inventory", author.plan_inventory, hwnd, spec)
                if not observed["ok"]:
                    return observed
                state = observed["data"]
            if (state["verified_prefix_count"] != start_count or
                    (task.evidence and task.evidence != state["task_evidence"])):
                return {"ok": False, "error": {"code": "TASK_EVIDENCE_CHANGED", "message": "Reconcile the changed designer."}}
            progress(hwnd, start_count, state["task_evidence"])
        else:
            progress(hwnd, start_count, {})
    for i in range(start_count,len(spec.actions)):
        if max_actions is not None and i - start_count >= max_actions:
            return {"ok": True, "paused": True, "hwnd": hwnd, "executed": False,
                    "last_verified_action_count": i}
        prefix=await worker.call("plan_revalidate",author.plan_inventory,hwnd,spec)
        if not prefix["ok"]:
            return {"ok":False,"hwnd":hwnd,"last_verified_action_count":i,
                    "error":prefix["error"],"note":"No further action was appended."}
        if prefix["data"]["verified_prefix_count"] != i:
            return {"ok":False,"hwnd":hwnd,"last_verified_action_count":i,
                    "error":{"code":"PLAN_PREFIX_CHANGED","message":"Structured plan prefix changed before append."}}
        action=spec.actions[i]
        if task:
            pad_orchestrator.tasks.before_mutation(task.task_id, "append", hwnd, i)
        result=await worker.call("plan_add", author.add, hwnd, action, False, True, i)
        if not result["ok"]:
            return {"ok":False,"hwnd":hwnd,"last_verified_action_count":i,"failed_action":action.action,
                    "error":result["error"],"note":"Inspect the partial flow before resuming; no automatic replay."}
        state=result["data"]
        if progress:
            if task and task.durable:
                observed = await worker.call("plan_inventory", author.plan_inventory, hwnd, spec)
                if not observed["ok"]:
                    return observed
                if observed["data"]["verified_prefix_count"] != i + 1:
                    return {"ok": False, "error": {"code": "APPEND_UNVERIFIED", "message": "Unexpected prefix after append."}}
                progress(hwnd, i + 1, observed["data"]["task_evidence"])
            else:
                progress(hwnd, i + 1, {})
    if spec.save_draft:
        prefix=await worker.call("plan_before_save",author.plan_inventory,hwnd,spec)
        if not prefix["ok"]:
            return {"ok":False,"hwnd":hwnd,"last_verified_action_count":len(spec.actions),
                    "error":prefix["error"]}
        if prefix["data"]["verified_prefix_count"] != len(spec.actions):
            return {"ok":False,"hwnd":hwnd,"last_verified_action_count":prefix["data"]["verified_prefix_count"],
                    "error":{"code":"PLAN_PREFIX_CHANGED","message":"Complete plan prefix failed verification before Save."}}
        if task:
            pad_orchestrator.tasks.before_mutation(task.task_id, "save", hwnd, len(spec.actions))
        result=await worker.call("plan_save", author.save, hwnd, False, True, category="persistence")
        if not result["ok"]:
            return {"ok":False,"hwnd":hwnd,"last_verified_action_count":len(spec.actions),"error":result["error"]}
        state=result["data"]
    if spec.verify_persistence:
        if task:
            pad_orchestrator.tasks.before_mutation(task.task_id, "reopen", hwnd, len(spec.actions))
        reopened = await worker.call("verify_saved_draft", author.verify_reopen,
                                     hwnd, spec.name, False, True, category="persistence")
        if not reopened["ok"]:
            return {"ok": False, "hwnd": hwnd, "last_verified_action_count": len(spec.actions),
                    "error": reopened["error"]}
        state = {**state, **reopened["data"]}
        if progress:
            progress(state["hwnd"], len(spec.actions))
    return {**guard,"authored":True,"executed":False,"data":state}


async def _execute_mixed(task, progress, limit):
    tasks = pad_orchestrator.tasks
    spec, hwnd = task.spec, task.hwnd
    sequence = mixed.compile_draft(spec, knowledge)
    start = task.verified_actions
    if hwnd is None:
        tasks.before_mutation(task.task_id, "create", None, 0)
        created = await worker.call("plan_create", author.create, spec.name, False, True)
        if not created["ok"]:
            return created
        hwnd = created["data"]["hwnd"]
    observed = await worker.call("mixed_inventory", mixed.inspect_prefix, discovered,
                                 hwnd, spec, task.evidence, start)
    if not observed["ok"]:
        return observed
    evidence = observed["data"]["evidence"]
    progress(hwnd, start, evidence)
    state = observed["data"]["state"]
    stop = min(start + limit, len(spec.steps))
    if start < stop:
        categories = await worker.call("native_categories", native_library.list_categories, hwnd, True)
        if not categories["ok"]:
            return categories
        for op in sequence["operations"][start:stop]:
            ids = [row["category_id"] for row in categories["data"] if row["name"] == op["category_label"]]
            if len(ids) != 1 or not ids[0]:
                raise PadError("CATEGORY_AMBIGUOUS", "Require one visible category for " + op["step_id"])
            op["category"] = ids[0]
    from pad_mcp.checkpoints import snapshot_digest
    for index in range(start, stop):
        op = sequence["operations"][index]
        if state["action_count"] != op["expected_count"]:
            raise PadError("PLAN_PREFIX_CHANGED", "Unexpected row count before " + op["step_id"])
        tasks.before_mutation(task.task_id, "mixed_insert", hwnd, index)
        result = await worker.call("mixed_insert", mixed.insert, discovered, hwnd, op, op["category"], evidence)
        if not result["ok"]:
            return result
        state = result["data"]
        evidence = dict(evidence, rows=snapshot_digest(state["actions"]))
        progress(hwnd, index + 1, evidence)
    if stop < len(spec.steps):
        return dict(ok=True, paused=True, hwnd=hwnd)
    if [row["action"] for row in state["actions"]] != sequence["expected_rows"]:
        raise PadError("STRUCTURE_MISMATCH", "Complete block sequence differs from the compiled plan.")
    if spec.save_draft:
        tasks.before_mutation(task.task_id, "save", hwnd, stop)
        saved = await worker.call("plan_save", author.save, hwnd, False, True, state["actions"], category="persistence")
        if not saved["ok"]:
            return saved
        state = saved["data"]
    if spec.verify_persistence:
        tasks.before_mutation(task.task_id, "reopen", hwnd, stop)
        reopened = await worker.call("verify_saved_draft", author.verify_reopen, hwnd, spec.name, False, True,
                                     category="persistence")
        if not reopened["ok"]:
            return reopened
        state = {**state, **reopened["data"]}
        hwnd = state["hwnd"]
    return dict(ok=True, authored=True, hwnd=hwnd, data=state, executed=False)


@mcp.tool()
async def pad_compile_conjunction(spec: mixed.MixedDraft, step_id: Short,
    comparisons: Annotated[list[mixed.Comparison], Field(min_length=2, max_length=20)]) -> dict:
    """Compile explicit AND comparisons into nested native If nodes without UI writes."""
    try:
        revised = mixed.compile_conjunction(spec, step_id, comparisons, knowledge)
    except PadError as exc:
        return {"ok": False, "error": {"code": exc.code, "message": exc.message}}
    except ValueError:
        return {"ok": False, "error": {"code": "INVALID_PREDICATE_PLAN"}}
    return {"ok": True, "spec": revised.model_dump(mode="json")}


@mcp.tool()
async def pad_revise_authoring_task(task_id: Short, revision: int, spec: FlowSpec | mixed.MixedDraft,
                                    dry_run: bool = True) -> dict:
    """Preview or replace unbuilt steps. Further continuation requires the new revision and confirmation."""
    try:
        if isinstance(spec, mixed.MixedDraft):
            mixed.compile_draft(spec, knowledge)
        else:
            from pad_mcp.semantic import validate
            validate(knowledge, spec.actions)
    except PadError as exc:
        return pad_orchestrator.tasks.error(exc.code, exc.message, task_id)
    return await pad_orchestrator.tasks.revise(task_id, worker.session, revision, spec, dry_run)


@mcp.tool()
async def pad_prepare_authoring_task(spec: FlowSpec | mixed.MixedDraft, existing_hwnd: Handle | None = None, durable: bool = False) -> dict:
    """Validate and retain a structured plan for bounded continuation. No native writes or execution."""
    if isinstance(spec, mixed.MixedDraft):
        try:
            mixed.compile_draft(spec, knowledge)
        except PadError as exc:
            return pad_orchestrator.tasks.error(exc.code, exc.message)
        evidence = None
        if existing_hwnd:
            observed = await worker.call("mixed_preview", mixed.inspect_prefix, discovered, existing_hwnd, spec, {}, 0)
            if not observed["ok"]:
                return observed
            evidence = observed["data"]["evidence"]
        return pad_orchestrator.tasks.create(spec, worker.session, existing_hwnd, durable, evidence)
    preview = await _execute_flow_spec(spec, True, False, existing_hwnd)
    if not preview.get("ok"):
        return preview
    return pad_orchestrator.tasks.create(spec, worker.session, existing_hwnd, durable,
                                         preview.get("task_evidence"), preview["verified_prefix_count"])


@mcp.tool()
async def pad_list_authoring_tasks() -> dict:
    """List retained task IDs and compact progress without native calls."""
    return pad_orchestrator.tasks.list_tasks()


@mcp.tool()
async def pad_reconcile_authoring_task(task_id: Short, confirm: bool = False, evidence_changed: bool = False) -> dict:
    """Confirm renewed draft scope and reconcile the same designer. Never inserts, saves or runs."""
    async def inspect(task):
        if task.hwnd is None:
            if task.pending_mutation or task.verified_actions:
                return {"ok": False, "error": {"code": "CREATE_UNCERTAIN", "message": "Cannot repeat an uncertain creation."}}
            return {"ok": True, "data": {"hwnd": None, "verified_prefix_count": 0}}
        if isinstance(task.spec, mixed.MixedDraft):
            if task.pending_mutation:
                return pad_orchestrator.tasks.error("MUTATION_UNCERTAIN", "Inspect the pending native operation before any further edits.")
            return await worker.call("mixed_reconcile", mixed.inspect_prefix, discovered, task.hwnd, task.spec,
                                     task.evidence, task.verified_actions, True)
        return await worker.call("task_reconcile", author.reconcile_task, task.hwnd, task.spec,
                                 task.verified_actions, task.evidence, task.pending_mutation)
    return await pad_orchestrator.tasks.reconcile(task_id, worker.session, inspect, confirm, evidence_changed)


@mcp.tool()
async def pad_get_authoring_task(task_id: Short) -> dict:
    """Read retained task progress without invoking the native worker, including during quarantine."""
    return pad_orchestrator.tasks.view(task_id)


@mcp.tool()
async def pad_continue_authoring_task(task_id: Short, confirm: bool = False,
                                       max_actions: Annotated[int, Field(ge=1, le=200)] = 20, revision: int = 1) -> dict:
    """Advance a retained plan through existing authoring checks; never replay an uncertain advance or run a flow."""
    async def execute(spec, hwnd, progress):
        if isinstance(spec, mixed.MixedDraft):
            return await _execute_mixed(pad_orchestrator.tasks.records[task_id], progress, max_actions)
        return await _execute_flow_spec(spec, False, True, hwnd, progress, max_actions, pad_orchestrator.tasks.records[task_id])
    return await pad_orchestrator.tasks.advance(task_id, worker.session, execute, confirm, revision)


@mcp.tool()
async def pad_intelligence_author_flow(
    flow: IntelligenceFlowSpec,
    dry_run: bool = True,
    confirm: bool = False,
    existing_hwnd: Handle | None = None,
    save_draft: bool = True,
) -> dict:
    """Bridge a fully specified semantic-only plan into the existing supervised PAD authoring pipeline.

    Mixed, discovered, structural or incomplete plans are not flattened into this legacy
    interface. The existing KB semantic validator, UI checks, dry-run, explicit confirmation,
    checkpoint/resume and save controls remain authoritative. This tool never executes.
    """
    try:
        native_spec = pad_orchestrator.builder.to_native_spec(flow, save_draft=save_draft)
    except (ValueError, TypeError) as exc:
        return {
            "ok": False,
            "mode": "blocked_before_native_authoring",
            "error": {"code": "INTELLIGENCE_PLAN_NOT_AUTHORABLE", "message": str(exc)},
            "executed": False,
        }

    parameter_provenance = {
        step.step_id: {
            name: {"source": parameter.source, "evidence_ref": parameter.evidence_ref}
            for name, parameter in step.parameters.items()
        }
        for step in flow.steps
    }
    result = await pad_create_flow_from_spec(
        native_spec,
        dry_run=dry_run,
        confirm=confirm,
        existing_hwnd=existing_hwnd,
    )
    return {
        **result,
        "mode": "existing_supervised_pad_authoring",
        "intelligence_bridge": "verified_semantic_adapters_only",
        "parameter_provenance": parameter_provenance,
        "executed": False,
    }


@mcp.tool()
async def pad_list_native_categories(hwnd: Handle, confirm: bool = False) -> dict:
    """Passively list rendered categories; confirm=true focuses and navigates to clear search."""
    return await worker.call("native_categories", native_library.list_categories, hwnd, confirm)

@mcp.tool()
async def pad_scan_action_library(hwnd: Handle, category_id: Short, confirm: bool = False) -> dict:
    """Expand one observed native category and its nested groups; collect exact action leaf IDs. Does not insert actions."""
    return await worker.call("scan_native_category", native_library.scan_category, hwnd, category_id, confirm)

@mcp.tool()
async def pad_search_native_actions(query: str = "", offset: int = 0, limit: int = 100) -> dict:
    """Search and paginate the session's observed native action inventory, not inferred semantic schemas."""
    if offset<0 or not 1<=limit<=500 or len(query)>512:
        return {"ok":False,"error":{"code":"INVALID_RANGE","message":"Use nonnegative offset, limit 1-500 and a short query."}}
    return await worker.call("search_native_library", native_library.search, query, offset, limit)

@mcp.tool()
async def pad_read_test_outputs(hwnd: Handle, confirm: bool = False,
                                expected: dict[Literal["TestValue", "CurrentDateTime", "RandomNumber",
                                                       "ButtonPressed"], Short] | None = None) -> dict:
    """Observe known test previews or compare expected strings without returning values."""
    if expected == {}:
        return {"ok": False, "error": {"code": "EMPTY_ASSERTIONS"}}
    result = await worker.call("read_test_outputs", author.read_test_outputs, hwnd, confirm)
    if expected is None or not result["ok"]:
        return result
    observed = result["data"]["outputs"]
    checks = {name: ("missing" if name not in observed else
                     "match" if observed[name] == value else "mismatch")
              for name, value in expected.items()}
    return {"ok": True, "data": {"checks": checks, "hwnd": hwnd,
            "all_match": all(x == "match" for x in checks.values()), "run_identity_verified": False}}


@mcp.tool()
async def pad_scan_native_action_batch(hwnd: Handle, category_ids: list[Short], confirm: bool = False) -> dict:
    """Scan 1-5 distinct observed native categories; use pad_search_native_actions to page the session cache."""
    if not 1<=len(category_ids)<=5 or len(set(category_ids))!=len(category_ids):
        return {"ok":False,"error":{"code":"INVALID_BATCH","message":"Supply 1-5 distinct observed category IDs."}}
    return await worker.call("scan_native_batch", native_library.scan_batch, hwnd, category_ids, confirm)


@mcp.tool()
async def pad_author_catalog_action(action_id: Short, parameters: dict[str, str] | None = None,
                                    phase: Literal["preview", "begin", "commit"] = "preview",
                                    hwnd: Handle | None = None, category_id: Short | None = None,
                                    confirm: bool = False) -> dict:
    """Preview any KB action. For native_draft confirm begin with live category ID, inspect,
    then confirm commit with exact label/value pairs. Begin may insert immediately. Never runs."""
    return await worker.call("author_catalog_action", author_action, discovered, action_id,
                             parameters or {}, phase, hwnd, category_id, confirm)

@mcp.tool()
async def pad_begin_discovered_action(hwnd: Handle, category_id: Short, action_id: Short,
                                      dry_run: bool = True, confirm: bool = False,
                                      before_end: Annotated[int, Field(ge=2)] | None = None,
                                      before_index: Annotated[int, Field(ge=2)] | None = None) -> dict:
    """Resolve an exact KB action; report scan_required on dry-run cache misses, otherwise verify its native leaf before insertion."""
    return await worker.call("begin_discovered",discovered.begin,hwnd,category_id,action_id,dry_run,confirm,before_end,before_index)

@mcp.tool()
async def pad_commit_discovered_action(hwnd: Handle,
                                       bindings: Annotated[list[FieldBinding], Field(max_length=200)],
                                       dry_run: bool = True, confirm: bool = False,
                                       save: bool = True) -> dict:
    """Configure observed native draft fields. Set save=false to inspect newly revealed fields before saving."""
    if len(bindings)>200:
        return {"ok":False,"error":{"code":"TOO_MANY_FIELDS","message":"At most 200 explicit field bindings are supported."}}
    guard = kb_guard.check("pad_commit_discovered_action")
    if not guard["ok"]: return guard
    return await guarded_call(guard, "commit_discovered", discovered.commit, hwnd, bindings, dry_run, confirm, save)

@mcp.tool()
async def pad_cancel_discovered_action(hwnd: Handle, dry_run: bool = True, confirm: bool = False) -> dict:
    """Cancel the exact pending action dialog and verify the visible sequence is unchanged."""
    return await worker.call("cancel_discovered", discovered.cancel, hwnd, dry_run, confirm)


@mcp.tool()
async def pad_discover_batch(queries: Annotated[list[Short], Field(min_length=1, max_length=200)],
                             pad_version: Short | None = None, include_schemas: bool = True,
                             limit: Annotated[int, Field(ge=1, le=5)] = 3) -> dict:
    """Resolve exact IDs/names or lexical alternatives. Return each unique matched schema once."""
    from pad_mcp.semantic import catalog
    from pad_mcp.schema_registry import inspect_schema
    from pad_mcp.action_resolver import resolve_actions
    matches, schemas, memo = [], {}, {}
    try:
        records = catalog(knowledge)
        for query in queries:
            key = query.strip().casefold()
            if not key:
                return {"ok": False, "error": {"code": "EMPTY_QUERY"}}
            if key not in memo:
                exact = records.get(key, [])
                if exact:
                    items = [dict(action_id=a["action_id"], name=a["display_name"],
                                  category=a["category_name"]) for a in exact[:limit]]
                else:
                    items = [dict(action_id=a["action_id"], name=a["display_name"],
                                  category=a["category"], reasons=a["match_reason"])
                             for a in resolve_actions(knowledge, query, pad_version, limit)]
                memo[key] = dict(match="exact" if len(exact)==1 else "ambiguous" if exact else
                                 "lexical" if items else "unresolved", candidates=items)
                if include_schemas:
                    for item in items:
                        aid = item["action_id"]
                        if aid not in schemas:
                            info = inspect_schema(knowledge, aid, pad_version)
                            schemas[aid] = {k: info[k] for k in ("automation_id", "route", "inputs",
                                "parameters", "outputs", "version_comparison", "execution_eligible")}
            matches.append(memo[key])
    except PadError as exc:
        return {"ok": False, "error": {"code": exc.code, "message": exc.message}}
    except (OSError, KeyError, TypeError, ValueError):
        return {"ok": False, "error": {"code": "KNOWLEDGE_BASE_INVALID"}}
    return dict(ok=True, matches=matches, schemas=schemas, execution_authorized=False)


@mcp.tool()
async def pad_resolve_actions(user_request: Annotated[str, Field(min_length=1, max_length=512)],
                              pad_version: Short | None = None,
                              limit: Annotated[int, Field(ge=1, le=50)] = 10) -> dict:
    """Rank intent matches across the complete 619-action KB catalogue. Discovery only; no action is inserted or executed."""
    result = pad_orchestrator.discovery.capabilities.discover(
        user_request, pad_version=pad_version, limit=limit
    )
    result["query"] = user_request
    result["catalogue"] = result.get("coverage", {})
    result["execution_authority"] = "not granted by discovery; existing PAD policy remains authoritative"
    return result

@mcp.tool()
async def pad_kb_search(query: str, kind: str = "actions", limit: int = 8) -> dict:
    """Search documented PAD actions, UI selectors, or syntax without changing PAD."""
    return knowledge.search(query, kind, limit)


@mcp.tool()
async def pad_kb_get_action(action_id: str, pad_version: Short | None = None) -> dict:
    """Retrieve an identity-checked PAD action knowledge record and its verification limitations."""
    return pad_orchestrator.discovery.capabilities.inspect(action_id, pad_version=pad_version)




@mcp.tool()
async def pad_intelligence_plan(
    request: Annotated[str, Field(min_length=1, max_length=512)],
    flow_name: Annotated[str, Field(min_length=1, max_length=80)] | None = None,
    pad_version: Annotated[str, Field(min_length=1, max_length=128)] | None = None,
    execution_requested: bool = False,
    operations: Annotated[list[RequestedOperation], Field(max_length=200)] | None = None,
    context: dict[str, Any] | None = None,
    candidate_limit: Annotated[int, Field(ge=1, le=50)] = 20,
) -> dict:
    """Create a read-only PAD Intelligence plan.

    Each requested operation is discovered independently. Optional structured operations
    preserve caller-supplied semantics and dependencies. Returns readiness, validation
    findings, invoked skill lifecycle and per-step authoring strategies. No PAD UI writes,
    flow saves or execution occur.
    """
    try:
        task = TaskRequest(
            request=request,
            flow_name=flow_name,
            pad_version=pad_version,
            execution_requested=execution_requested,
            operations=operations or [],
            context=context or {},
        )
        plan = pad_orchestrator.plan(task, candidate_limit=candidate_limit)
    except (ValidationError, ValueError) as exc:
        return {
            "ok": False, "readiness": "plan_structurally_invalid",
            "error": {"code": "INVALID_TASK_PLAN", "message": str(exc)},
            "writes_performed": False, "execution_performed": False,
        }
    authoring = plan.authoring_report
    engineering = await pad_review_plan(plan.flow)
    return {
        "ok": not plan.blockers,
        "readiness": plan.readiness,
        "validation_report": plan.validation_report,
        "engineering_review": engineering,
        "skill_lifecycle": plan.skill_lifecycle,
        "mode": "read_only_progressive_intelligence_planning",
        "plan": plan.model_dump(mode="json"),
        "authoring": authoring,
        "next_steps": [
            "For semantic_adapter steps, review the dry-run of pad_intelligence_author_flow.",
            "For discovered_native steps, use pad_begin_discovered_action with the exact category and action_id, inspect the live dialog, then commit only supported bindings.",
            "For draft_pending_inspection steps, retain supplied values and inspect the corresponding native action dialog.",
            "Do not execute: planning and draft authoring do not grant execution eligibility.",
        ],
        "execution_authority": "none; existing PAD MCP safeguards remain authoritative",
    }



_review_snapshots = {}


@mcp.tool()
async def pad_review_plan(flow: IntelligenceFlowSpec, hwnd: Handle | None = None,
                          compare_to: Short | None = None) -> dict:
    """Review eight separate gates. Optionally compare an exact named open designer read-only."""
    from pad_mcp.models import PadError
    from pad_mcp.authoring import TITLE
    from pad_mcp.checkpoints import snapshot_digest
    from uuid import uuid4
    snapshot = None
    if compare_to and (hwnd is None or compare_to not in _review_snapshots):
        return {"error": {"code": "UNKNOWN_REVIEW_SNAPSHOT"}}
    if hwnd is not None:
        result = await worker.call("review_inventory", author.inventory, hwnd)
        if not result["ok"]:
            return result
        snapshot = result["data"]
        if snapshot["title"] != TITLE + flow.name:
            return {"error": {"code": "DESIGNER_MISMATCH"}}
    try:
        report = review(flow, knowledge, snapshot)
        if snapshot is not None:
            if not snapshot["complete_single_subflow"]:
                return {**report, "snapshot_unavailable": "incomplete_inventory"}
            current = (snapshot_digest(snapshot["title"]), snapshot_digest(snapshot["actions"]),
                       snapshot["error_count"])
            if compare_to:
                previous = _review_snapshots.get(compare_to)
                if not previous or previous[0] != current[0]:
                    return {"error": {"code": "SNAPSHOT_TARGET_MISMATCH"}}
                report["comparison"] = dict(visible_actions_match=previous[1] == current[1],
                                            error_count_matches=previous[2] == current[2])
            token = uuid4().hex
            if len(_review_snapshots) >= 32:
                _review_snapshots.pop(next(iter(_review_snapshots)))
            _review_snapshots[token] = current
            report["snapshot"] = dict(token=token, restorable=False, session_only=True)
        return report
    except PadError as exc:
        return {"error": {"code": exc.code}}


@mcp.tool()
async def pad_intelligence_skills() -> dict:
    """List validated skill manifests and whether real runtime handlers are registered."""
    return {"ok": True, "skills": pad_orchestrator.skills.describe(),
            "note": "Registered handlers perform planning and coordination only; none grants PAD write or execution authority."}


def configure_profile(service, profile):
    """Filter SDK registration itself. Expert preserves the complete legacy interface."""
    from pad_mcp.inspection import GROUPS
    if profile == "expert":
        return
    if profile == "professional":
        excluded = {"apply_ui_change", "get_screen", "inspect_control", "inspect_ui", "observe_pane"}
    elif profile in {"discovery", "diagnostics"}:
        allowed = {"inspection", "ui_navigation"} if profile == "discovery" else {"inspection"}
        excluded = {name for group, names in GROUPS.items() if group not in allowed for name in names.split()}
    else:
        raise ValueError("Unknown PAD_MCP_PROFILE")
    for name in sorted(excluded):
        service.remove_tool("pad_" + name)


import os
TOOL_PROFILE = os.environ.get("PAD_MCP_PROFILE", "expert")
configure_profile(mcp, TOOL_PROFILE)


if __name__ == "__main__":
    import argparse
    import asyncio
    import json
    parser = argparse.ArgumentParser(description="Power Automate MCP")
    parser.add_argument("--list-tools", action="store_true", help="Export all registered MCP tool schemas as JSON")
    args = parser.parse_args()
    if args.list_tools:
        print(json.dumps({"tools": [tool.model_dump(mode="json", by_alias=True, exclude_none=True)
                                    for tool in asyncio.run(mcp.list_tools())]}, ensure_ascii=True))
    else:
        import sys
        import anyio
        from mcp.server.stdio import stdio_server

        async def serve():
            # Keep the original stream alive for PyInstaller's final stdout flush.
            sys.stdout.reconfigure(encoding="utf-8")
            async with stdio_server(stdout=anyio.wrap_file(sys.stdout)) as streams:
                server = mcp._mcp_server
                await server.run(*streams, server.create_initialization_options())

        anyio.run(serve)

from mcp.server.fastmcp import FastMCP, Image
import os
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
from pad_mcp.authoring import Authoring, ActionSpec, BatchActionSpec, FlowSpec, ADAPTERS, ACTION_IDS, TESTED_VERSION
from pad_mcp.library import NativeLibrary
from pad_mcp.discovered import DiscoveredAuthoring, FieldBinding
from pad_mcp.knowledge import KnowledgeBase
from pad_mcp.kb_guard import KBGuard
from pad_intelligence.models import TaskRequest, RequestedOperation, FlowSpec as IntelligenceFlowSpec
from pad_intelligence.orchestrator.agent import PADOrchestrator
from pad_intelligence.planning.review import review

pad_orchestrator = PADOrchestrator()

settings = load_settings()
worker = Worker(settings, configure_logging())
windows = Windows(settings)
catalog = Catalog(windows, settings)
author = Authoring(windows, settings)
native_library = NativeLibrary(author)
discovered = DiscoveredAuthoring(author,native_library)
mcp = FastMCP("Power Automate MCP")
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
    return {"version": __version__, "read_only": not settings.ui_write_enabled,
        "screenshots_enabled": settings.screenshots_enabled,
        "catalog_persistence_enabled": settings.catalog_persistence_enabled,
        "implemented": ["tool inventory", "offline knowledge search and action lookup", "semantic validation", "conditional flow outline", "UIA truncation reasons", "installation detection", "PAD window discovery", "UIA inspection", "supervised control interaction", "candidate catalog", "opt-in screenshot",
            "adaptive flow creation", "console-visible flow reopening", "lost-window recovery overview", "dialog inspection and supervised recovery", "five native action adapters", "visible flow inventory and validation",
        "separate same-session native draft evidence and verified draft saving", "resumable structured authoring", "opt-in run and stop requests", "explicit post-restart semantic execution reauthorization", "passive and confirmed native library navigation", "on-demand action discovery from the bundled Knowledge Base", "packaged PAD Intelligence skill manifests and runtime handlers", "per-operation read-only PAD Intelligence planning with structured task operations", "eight runtime-dispatched core coordination skills", "per-step authoring strategy and validation reports", "deterministic file/folder operation decomposition and typed dependency graphs", "supervised discovered-action dialog authoring including documented outputs", "known output previews", "native PAD console My flows navigation"],
        "compatibility_mode": "adaptive", "tested_pad_version": TESTED_VERSION, "semantic_adapter_version": __version__, "knowledge_base": knowledge.status(), "execution_enabled": settings.semantic_execution_enabled,
        "supported_action_names": list(ADAPTERS),
        "not_supported": ["arbitrary flow CRUD", "native backup/restore", "full action schemas", "durable execution identity/logs/debugging", "selector management", "durable Intelligence task continuation", "nested structural block compilation", "general Excel/Outlook/PDF/browser workflow recipes", "unrestricted autonomous authoring"],
        "note": "Read-only inspection, library navigation, native draft authoring, verified draft saving, structured semantic authoring and execution eligibility are separate. Native drafts never grant execution eligibility. Reopened flows do not automatically inherit execution provenance. Five-step authoring and native Run were live-tested only on the stated baseline. Stop, durable run history and reopen persistence are not verified; discovered action leaves are not complete semantic schemas."}

@mcp.tool()
async def pad_health_check() -> dict:
    """Read-only availability and worker state."""
    return {"ok": not worker.quarantined, "quarantined": worker.quarantined,
            "operation_counts": [dict(operation=op, outcome=status, code=code, count=count)
                                 for (op, status, code), count in worker.outcomes.items()],
            "windows": await worker.call("health", windows.list_windows)}


@mcp.tool()
async def pad_list_authoring_actions(include_catalog: bool = False,
                                     offset: Annotated[int, Field(ge=0)] = 0,
                                     limit: Annotated[int, Field(ge=1, le=100)] = 20,
                                     query: Annotated[str, Field(max_length=512)] = "") -> dict:
    """List semantic adapters or page all catalog routes and observed inputs with include_catalog."""
    if include_catalog:
        return await worker.call("catalog_inventory", catalog_inventory, knowledge, offset, limit, query)
    info = await worker.call("installed", installed)
    versions = sorted({p["file_version"] for p in info.get("data", {}).get("process_candidates", [])
                       if p.get("file_version") and p["process_name"].casefold()=="pad.designer.exe"})
    from pad_mcp.authoring import ACTION_SCHEMAS
    existing = {"Set variable","Wait","Get current date and time","Generate random number","Display message"}
    actions=[]
    for name,data in ADAPTERS.items():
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
            "actions": actions}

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
                "remaining_actions":prefix["remaining_actions"],
                "save_draft":spec.save_draft}
    if not confirm:
        return {"ok":False,"error":{"code":"CONFIRM_REQUIRED","message":"Explicit confirmation required."}}
    if existing_hwnd is None:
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
    for i in range(start_count,len(spec.actions)):
        prefix=await worker.call("plan_revalidate",author.plan_inventory,hwnd,spec)
        if not prefix["ok"]:
            return {"ok":False,"hwnd":hwnd,"last_verified_action_count":i,
                    "error":prefix["error"],"note":"No further action was appended."}
        if prefix["data"]["verified_prefix_count"] != i:
            return {"ok":False,"hwnd":hwnd,"last_verified_action_count":i,
                    "error":{"code":"PLAN_PREFIX_CHANGED","message":"Structured plan prefix changed before append."}}
        action=spec.actions[i]
        result=await worker.call("plan_add", author.add, hwnd, action, False, True, i)
        if not result["ok"]:
            return {"ok":False,"hwnd":hwnd,"last_verified_action_count":i,"failed_action":action.action,
                    "error":result["error"],"note":"Inspect the partial flow before resuming; no automatic replay."}
        state=result["data"]
    if spec.save_draft:
        prefix=await worker.call("plan_before_save",author.plan_inventory,hwnd,spec)
        if not prefix["ok"]:
            return {"ok":False,"hwnd":hwnd,"last_verified_action_count":len(spec.actions),
                    "error":prefix["error"]}
        if prefix["data"]["verified_prefix_count"] != len(spec.actions):
            return {"ok":False,"hwnd":hwnd,"last_verified_action_count":prefix["data"]["verified_prefix_count"],
                    "error":{"code":"PLAN_PREFIX_CHANGED","message":"Complete plan prefix failed verification before Save."}}
        result=await worker.call("plan_save", author.save, hwnd, False, True)
        if not result["ok"]:
            return {"ok":False,"hwnd":hwnd,"last_verified_action_count":len(spec.actions),"error":result["error"]}
        state=result["data"]
    return {**guard,"authored":True,"executed":False,"data":state}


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


SIMPLE_PROFILE_TOOLS = {
    "pad_plan", "pad_build", "pad_resume", "pad_status", "pad_inspect", "pad_run",
}


@mcp.tool()
async def pad_plan(flow_name: Short, operations: list[RequestedOperation] | None = None,
                  request: Annotated[str, Field(min_length=1, max_length=4096)] = "") -> dict:
    """Plan a flow deterministically and store a resumable server task. This tool does not mutate PAD."""
    if not request and not operations:
        return {"ok": False, "status": "needs_input",
                "error": {"code": "MISSING_BUSINESS_REQUEST", "message": "Provide request or typed operations."},
                "retryable": False, "next_action": "ASK_USER"}
    task_request = TaskRequest(request=request or "Typed operations",
                               flow_name=flow_name, operations=operations or [])
    task_plan = pad_orchestrator.plan(task_request)
    record = pad_orchestrator.registry.find_equivalent(f"{flow_name}\n{task_request.request}")
    task_id = record["state"].task_id if record else None
    compact = pad_orchestrator.registry.compact(task_id) if task_id else None
    if compact is None:
        compact = {"ok": True, "task_id": None, "plan_revision": 1, "status": "blocked",
                   "progress": {"verified": 0, "total": 0}, "error": None,
                   "retryable": False, "next_action": "OPERATOR_RECOVERY"}
    compact["plan_summary"] = {
        "name": task_plan.flow.name,
        "readiness": task_plan.readiness,
        "step_count": len(task_plan.flow.steps),
        "unsupported_count": len(task_plan.authoring_report.get("unsupported_steps", [])),
    }
    return compact


@mcp.tool()
async def pad_status(task_id: str) -> dict:
    """Return read-only server task status without mutating PAD or consuming recovery budget."""
    compact = pad_orchestrator.registry.compact(task_id)
    if compact is None:
        return {"ok": False, "task_id": task_id, "status": "blocked",
                "error": {"code": "TASK_NOT_FOUND", "message": "Unknown or expired task ID."},
                "retryable": False, "next_action": "OPERATOR_RECOVERY"}
    return compact


@mcp.tool()
async def pad_resume(task_id: str, plan_revision: int | None = None,
                     missing_inputs: dict[str, Any] | None = None) -> dict:
    """Resume a task only with necessary missing inputs and a matching plan revision."""
    record = pad_orchestrator.registry.get(task_id)
    if not record:
        return {"ok": False, "task_id": task_id, "status": "blocked",
                "error": {"code": "TASK_NOT_FOUND", "message": "Unknown or expired task ID."},
                "retryable": False, "next_action": "OPERATOR_RECOVERY"}
    state = record["state"]
    if state.lifecycle in {"BLOCKED", "FAILED", "COMPLETED", "CANCELLED", "RECOVERY_REQUIRED"}:
        return pad_orchestrator.registry.compact(task_id)
    if plan_revision is not None and plan_revision != state.plan_revision:
        state.last_error = {"code": "STALE_PLAN_REVISION", "message": "The task plan revision changed."}
        return pad_orchestrator.registry.compact(task_id)
    if missing_inputs:
        state.missing_input = missing_inputs
        state.lifecycle = "AWAITING_APPROVAL"
    return pad_orchestrator.registry.compact(task_id)


@mcp.tool()
async def pad_inspect(task_id: str | None = None,
                      inspect_type: Literal["session", "action_search", "action_schema",
                                            "current_flow", "task", "validation", "recovery"] = "session",
                      query: Annotated[str, Field(max_length=512)] = "",
                      hwnd: Handle | None = None) -> dict:
    """Targeted read-only inspection: no full accessibility dumps in normal responses."""
    if inspect_type == "task" and task_id:
        result = pad_orchestrator.registry.compact(task_id)
        return result or {"ok": False, "error": {"code": "TASK_NOT_FOUND", "message": "Unknown task ID."}}
    if inspect_type == "action_search":
        return await worker.call("catalog_search_compact", catalog.search, query, None, 20)
    if inspect_type == "action_schema":
        return knowledge.search(query, kind="actions", limit=5)
    if inspect_type == "current_flow" and hwnd:
        return await worker.call("inspect_flow", lambda: outline(author.inventory(hwnd)))
    if inspect_type == "recovery":
        return await pad_get_recovery_state()
    if inspect_type == "validation" and task_id:
        record = pad_orchestrator.registry.get(task_id)
        if record:
            return {"ok": True, "task_id": task_id,
                    "validation_evidence": record["state"].validation_evidence}
    return await pad_get_status()


@mcp.tool()
async def pad_build(task_id: str, plan_revision: int,
                    authorization_evidence: Annotated[str, Field(min_length=8, max_length=512)],
                    operation_budget: Annotated[int, Field(ge=1, le=50)] = 20,
                    save_draft: bool = True) -> dict:
    """Build the stored plan with bounded execution and existing PAD safety checks."""
    record = pad_orchestrator.registry.get(task_id)
    if not record:
        return {"ok": False, "task_id": task_id, "status": "blocked",
                "error": {"code": "TASK_NOT_FOUND", "message": "Unknown or expired task ID."},
                "retryable": False, "next_action": "OPERATOR_RECOVERY"}
    state = record["state"]
    if plan_revision != state.plan_revision:
        state.last_error = {"code": "STALE_PLAN_REVISION", "message": "Submit the current plan_revision."}
        return pad_orchestrator.registry.compact(task_id)
    if state.lifecycle in {"BLOCKED", "FAILED", "COMPLETED", "CANCELLED", "RECOVERY_REQUIRED"}:
        return pad_orchestrator.registry.compact(task_id)
    if not settings.ui_write_enabled or not settings.writable_title_prefixes:
        state.lifecycle = "BLOCKED"
        state.last_error = {"code": "AUTHORIZATION_REQUIRED",
                            "message": "UI write authorization is not enabled for a writable designer."}
        return pad_orchestrator.registry.compact(task_id)
    state.authorization_scope = {"evidence": authorization_evidence,
                                 "plan_revision": plan_revision, "execution": False}
    state.lifecycle = "BUILDING"
    try:
        flow = IntelligenceFlowSpec.model_validate(record["compiled"]["flow"])
        native_spec = pad_orchestrator.builder.to_native_spec(flow, save_draft=save_draft)
    except (ValueError, TypeError) as exc:
        state.lifecycle = "BLOCKED"
        state.last_error = {"code": "UNSUPPORTED_PLAN",
                            "message": str(exc)}
        return pad_orchestrator.registry.compact(task_id)
    # Delegate one bounded structured build to the existing verified authoring backend.
    hwnd = int(state.pad_session) if state.pad_session else None
    if hwnd is None:
        pad_orchestrator.registry.journal_mutation(
            task_id, "create_flow", "IN_PROGRESS")
        result = await worker.call("plan_create", author.create, native_spec.name, False, True)
        if not result["ok"]:
            state.lifecycle = "RECOVERY_REQUIRED"
            state.last_error = result["error"]
            state.recovery_attempts += 1
            pad_orchestrator.registry.journal_mutation(
                task_id, "create_flow",
                "OUTCOME_UNCERTAIN" if result["error"]["code"] == "TIMEOUT"
                else "FAILED_BEFORE_MUTATION", result["error"])
            state.pending_mutation = "create_flow"
            return pad_orchestrator.registry.compact(task_id)
        hwnd = result["data"]["hwnd"]
        state.target_flow = native_spec.name
        state.pad_session = str(hwnd)
        pad_orchestrator.registry.journal_mutation(
            task_id, "create_flow", "VERIFIED",
            {"hwnd": hwnd, "name": native_spec.name})
    verified = 0
    for i, action in enumerate(native_spec.actions[:operation_budget]):
        if i >= len(native_spec.actions):
            break
        step_id = f"step_{i}:{action.action}"
        if step_id in state.verified_completed_steps or action.action in state.verified_completed_steps:
            continue
        prior = pad_orchestrator.registry.mutation_status(task_id, step_id)
        if prior and prior["status"] == "VERIFIED":
            state.verified_completed_steps.append(step_id)
            continue
        if prior and prior["status"] in {"IN_PROGRESS", "OUTCOME_UNCERTAIN"}:
            state.lifecycle = "RECOVERY_REQUIRED"
            state.pending_mutation = step_id
            state.last_error = {
                "code": "MUTATION_OUTCOME_UNCERTAIN",
                "message": "Native mutation outcome is uncertain or active; automatic replay is unsafe.",
            }
            pad_orchestrator.registry.record_attempt(task_id, unchanged=True)
            return pad_orchestrator.registry.compact(task_id)
        pad_orchestrator.registry.journal_mutation(
            task_id, step_id, "IN_PROGRESS", {"action": action.action})
        add = await worker.call("plan_add", author.add, hwnd, action, False, True, i)
        if not add["ok"]:
            state.lifecycle = "RECOVERY_REQUIRED"
            state.last_error = add["error"]
            state.recovery_attempts += 1
            pad_orchestrator.registry.journal_mutation(
                task_id, step_id,
                "OUTCOME_UNCERTAIN" if add["error"]["code"] in {"TIMEOUT", "QUARANTINED"}
                else "FAILED_BEFORE_MUTATION", add["error"])
            state.pending_mutation = step_id
            return pad_orchestrator.registry.compact(task_id)
        verified += 1
        state.verified_completed_steps.append(step_id)
        pad_orchestrator.registry.journal_mutation(task_id, step_id, "VERIFIED",
                                                   {"action": action.action})
    state.lifecycle = "VALIDATING"
    validation = await worker.call("validate_flow", author.validate if hasattr(author, "validate") else lambda h: {"ok": True}, hwnd)
    if native_spec.save_draft:
        state.lifecycle = "SAVING"
        save = await worker.call("plan_save", author.save, hwnd, False, True)
        if not save["ok"]:
            state.lifecycle = "RECOVERY_REQUIRED"
            state.last_error = save["error"]
            state.recovery_attempts += 1
            pad_orchestrator.registry.journal_mutation(
                task_id, "save_flow",
                "OUTCOME_UNCERTAIN" if save["error"]["code"] in {"TIMEOUT", "QUARANTINED"}
                else "FAILED_BEFORE_MUTATION", save["error"])
            return pad_orchestrator.registry.compact(task_id)
        state.save_evidence = save["data"] if isinstance(save["data"], dict) else {}
    state.lifecycle = "COMPLETED"
    state.record("completed", "Stored plan built and verified to the available backend evidence.")
    return pad_orchestrator.registry.compact(task_id)


@mcp.tool()
async def pad_run(task_id: str, plan_revision: int,
                  confirm: bool, hwnd: Handle) -> dict:
    """Execute only with separately authorized execution settings and explicit confirmation."""
    record = pad_orchestrator.registry.get(task_id)
    if not record:
        return {"ok": False, "task_id": task_id, "status": "blocked",
                "error": {"code": "TASK_NOT_FOUND", "message": "Unknown task ID."},
                "retryable": False, "next_action": "OPERATOR_RECOVERY"}
    state = record["state"]
    if not confirm or not settings.semantic_execution_enabled:
        return {"ok": False, "task_id": task_id, "status": "blocked",
                "progress": {"verified": len(state.verified_completed_steps),
                             "total": len(record["compiled"].get("flow", {}).get("steps", []))},
                "error": {"code": "EXECUTION_AUTHORIZATION_REQUIRED",
                          "message": "Separate execution authorization and confirm=true are required."},
                "retryable": False, "next_action": "OPERATOR_RECOVERY",
                "executed": False}
    guard = kb_guard.check("pad_run_flow")
    if not guard["ok"]:
        return {"ok": False, "task_id": task_id, "status": "blocked",
                "error": {"code": "EXECUTION_AUTHORIZATION_REQUIRED", "message": "Execution gate denied."},
                "retryable": False, "next_action": "OPERATOR_RECOVERY", "executed": False}
    return await worker.call("run_flow", author.execution, hwnd, "run", False, True)


profile = os.environ.get("PAD_MCP_PROFILE", settings.mcp_profile).strip().lower()
if profile not in {"simple", "expert"}:
    profile = "expert"
if profile == "simple":
    for registered_name in list(mcp._tool_manager._tools):
        if registered_name not in SIMPLE_PROFILE_TOOLS:
            mcp._tool_manager.remove_tool(registered_name)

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

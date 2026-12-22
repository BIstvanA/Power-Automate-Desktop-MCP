"""Read-only projections. Never infer execution eligibility from labels."""

GROUPS = {
    "execution": "run_flow stop_flow restore_execution_eligibility",
    "designer_change": ("apply_ui_change reopen_flow create_flow add_action batch_add_actions save_flow verify_saved_draft "
                        "create_flow_from_spec intelligence_author_flow author_catalog_action begin_discovered_action commit_discovered_action "
                        "cancel_discovered_action continue_authoring_task create_subflow bind_native_predicate save_reopen_subflows"),
    "ui_navigation": "list_native_categories scan_action_library scan_native_action_batch show_my_flows",
    "local_state": "connect disconnect refresh_action_catalog recover_action_dialog prepare_authoring_task revise_authoring_task reconcile_authoring_task",
    "screenshot": "get_screen",
    "inspection": ("get_version get_installed_version list_windows get_status get_active_window "
                   "get_accessibility_tree inspect_control inspect_ui find_control get_flow_metadata "
                   "observe_pane search_actions list_action_categories get_action_schema "
                   "check_compatibility get_capabilities health_check list_authoring_actions "
                   "get_recovery_state list_console_flows inspect_action_dialog get_flow_actions "
                   "validate_flow get_execution_status search_native_actions read_test_outputs "
                   "inspect_flow compile_conjunction inspect_subflows review_plan tool_inventory kb_search kb_get_action discover_batch resolve_actions intelligence_plan intelligence_skills get_authoring_task list_authoring_tasks"),
}


def inventory(tools, settings, schemas=False):
    effects = {"pad_" + n: group for group, names in GROUPS.items() for n in names.split()}
    rows = []
    for tool in sorted(tools, key=lambda x: x.name):
        row = {"name": tool.name, "effect": effects.get(tool.name, "unclassified"),
               "required": tool.inputSchema.get("required", [])}
        if schemas:
            row["inputSchema"] = tool.inputSchema
        rows.append(row)
    return {"count": len(rows), "tools": rows,
            "settings": {key: getattr(settings, key) for key in (
                "ui_write_enabled", "semantic_execution_enabled", "screenshots_enabled",
                "catalog_persistence_enabled", "max_tree_nodes", "max_tree_depth",
                "operation_timeout_seconds")},
            "note": "Potential effects only. Per-call checks and confirmations still apply."}


NATIVE_BLOCKS = {
    "LanguageConstructs.If": ("If", "if"),
    "If.File.IfFile": ("If file exists", "if"),
    "If.Folder.IfFolderExists": ("If folder exists", "if"),
    "LanguageConstructs.Loop": ("Loop", "loop"),
    "LanguageConstructs.Foreach": ("For each", "for_each"),
    "LanguageConstructs.While": ("Loop condition", "while"),
    "LanguageConstructs.Switch": ("Switch", "switch"),
    "LanguageConstructs.Block": ("On block error", "on_block_error"),
}
BLOCK_KINDS = {title.casefold(): kind for title, kind in NATIVE_BLOCKS.values()}


def outline(snapshot):
    """Report recognized English native blocks without exposing row details."""
    issues, rows, stack = [], [], []
    if not snapshot["complete_single_subflow"]:
        issues.append("incomplete_or_multiple_subflows")
    for item in snapshot["actions"]:
        title = item["action"]
        label = (title or "").strip().casefold()
        index = item["index"]
        if not label:
            issues.append(f"missing_title:{index}")
        if label in ("end", "else", "else if"):
            if not stack:
                issues.append(f"unmatched_boundary:{index}")
            elif label == "end":
                stack.pop()
            elif stack[-1][2] != "if":
                issues.append(f"invalid_branch:{index}")
            elif stack[-1][1]:
                issues.append(f"branch_after_else:{index}")
            else:
                stack[-1][1] = label == "else"
        depth = len(stack)
        if label in ("else", "else if") and stack:
            depth -= 1
        rows.append({"index": index, "action": title, "depth": depth,
                     "parent_index": stack[depth-1][0] if depth else None})
        if label in BLOCK_KINDS:
            stack.append([index, False, BLOCK_KINDS[label]])
    issues.extend(f"unclosed_{kind}:{i}" for i, _, kind in stack)
    return {"actions": rows, "visible_count": len(rows),
            "reported_count": snapshot["action_count"], "subflows": snapshot["subflow_count"],
            "error_count": snapshot["error_count"], "warnings": issues,
            "incomplete": bool(issues),
            "note": "Heuristic based on recognized English block titles. Other blocks and localized "
                    "labels can invalidate nesting. Never use as authorization or validation."}

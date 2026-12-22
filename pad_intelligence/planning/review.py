"""Read-only engineering review. Client-supplied lifecycle flags are not evidence."""
from collections import Counter
from pad_mcp.authoring import ActionSpec
from pad_mcp.models import PadError
from pad_mcp.schema_registry import compile_inputs, schema
from pad_mcp.semantic import catalog, resolve, validate
from .structure import analyze
from pad_mcp.inspection import NATIVE_BLOCKS


def draft_sequence(flow, records, analysis, *, include_bindings=False):
    """Compile explicit preorder nodes into supervised insertions from an empty Main."""
    if analysis["structural_errors"] or analysis["dataflow_errors"] or not flow.steps:
        return {"available": False, "reason": "invalid_or_empty_structure"}
    rows, operations, boundaries = [], [], {}
    branch_kinds = {"LanguageConstructs.Else": "else", "LanguageConstructs.ElseIf": "else_if",
                    "LanguageConstructs.Case": "case"}
    loop_jumps = {"LanguageConstructs.Break": "break", "LanguageConstructs.Continue": "continue"}
    expression_labels = {"switch": "Value to check", "case": "Value to compare",
                         "for_each": "Value to iterate"}
    for step in flow.steps:
        try:
            info = schema(resolve(records, step.action_id or ""))
            if (info["action_id"], info["automation_id"], info["category"], info["name"]) != (
                    step.action_id, step.automation_id, step.category, step.display_name):
                raise ValueError
            native = step.automation_id
            block = NATIVE_BLOCKS.get(native)
            branch = branch_kinds.get(native)
            kind = block[1] if block else branch or loop_jumps.get(native)
            if step.structural_kind != kind:
                raise ValueError
            parameters = {k: v.value for k,v in step.parameters.items()}
            if step.expression:
                label = expression_labels.get(kind)
                # Pass a single PAD operand through verbatim. Full predicates
                # require explicit native operand and operator mappings.
                if label is None or label in parameters:
                    raise ValueError
                parameters[label] = step.expression
            if (info["route"] not in {"native_draft", "semantic"} and
                    (native not in loop_jumps and native != "LanguageConstructs.Else" or parameters)):
                raise ValueError
            operator = parameters.pop("Operator", None) if kind in {"if", "else_if", "while"} else None
            if operator is not None and (not isinstance(operator, str) or not operator.strip() or len(operator) > 512):
                raise ValueError
            bindings = compile_inputs(info, parameters)
            boundary = boundaries[step.parent_id] if step.parent_id else None
            at = rows.index(boundary) if boundary else len(rows)
        except (PadError, ValueError, TypeError, KeyError):
            return {"available": False, "reason": "manual_mapping_required", "step_id": step.step_id}
        operations.append(dict(step_id=step.step_id, action_id=step.action_id,
                               category_label=step.category, before_end=at+1 if boundary else None,
                               expected_count=len(rows), binding_count=len(bindings)))
        if include_bindings:
            operations[-1]["bindings"] = bindings
            operations[-1]["operator"] = operator
        rows.insert(at, (step.step_id, step.display_name))
        if block:
            boundaries[step.step_id] = (step.step_id, "End")
            rows.insert(at+1, boundaries[step.step_id])
        elif branch:
            boundaries[step.step_id] = boundary
    return {"available": True, "operations": operations, "expected_rows": [n for _, n in rows],
            "requires_live_inspection": True, "execution_authorized": False}


def review(flow, kb, snapshot=None):
    analysis = analyze(flow)
    records = catalog(kb)
    routes, specs, names, issues, pending = [], [], [], [], []
    unresolved = []
    for step in flow.steps:
        key = step.step_id
        route = "manual_structure" if step.structural_kind else "resolve_identity"
        operation = step.requested_operation
        if operation and operation.unresolved_information:
            unresolved.append(key)
        if not step.structural_kind:
            try:
                info = schema(resolve(records, step.action_id or ""))
                if (step.action_id, step.automation_id, step.display_name, step.category) != (
                        info["action_id"], info["automation_id"], info["name"], info["category"]):
                    raise ValueError("identity mismatch")
                names.append(info["name"])
                params = {k: v.value for k, v in step.parameters.items()}
                if info["route"] == "semantic":
                    specs.append(ActionSpec(action=info["name"], parameters=params))
                    route = "semantic_preview"
                else:
                    pending.append(key)
                    route = info["route"]
                    if route == "native_draft":
                        compile_inputs(info, params)
            except PadError as exc:
                route = "review_inputs"
                issues.append(dict(step_id=key, code=getattr(exc, "code", "IDENTITY_OR_PARAMETERS")))
            except (ValueError, TypeError):
                route = "review_inputs"
                try:
                    current=schema(resolve(records, step.action_id or ""))
                    mismatch=((step.action_id, step.automation_id, step.display_name, step.category) !=
                              (current["action_id"],current["automation_id"],current["name"],current["category"]))
                    if mismatch:
                        issues.append(dict(step_id=key, code="IDENTITY_OR_PARAMETERS"))
                except (PadError, ValueError, TypeError):
                    pass
        routes.append(dict(step_id=key, route=route))
    if specs and len(specs) == len(flow.steps):
        try:
            validate(kb, specs)
        except PadError as exc:
            issues.append(dict(code=exc.code))
    gates = dict.fromkeys(("planning", "schema", "dataflow", "structure", "designer",
                           "persistence", "runtime", "acceptance"), "unobserved")
    gates["planning"] = "incomplete" if unresolved or not flow.steps or not flow.objective.strip() else "specified"
    gates["schema"] = ("failed" if issues else "incomplete" if pending or not specs or
                       len(specs) != len(flow.steps) else "adapter_checked")
    gates["dataflow"] = ("failed" if analysis["dataflow_errors"] else
                         "requires_review" if analysis["warnings"] else "static_checks_passed")
    structured = any(s.structural_kind or s.parent_id or s.expression for s in flow.steps)
    gates["structure"] = ("failed" if analysis["structural_errors"] else
                          "manual_native_verification" if structured else "flat")
    sequence = draft_sequence(flow, records, analysis)
    if sequence["available"]:
        names = sequence["expected_rows"]
    if snapshot is not None and (sequence["available"] or (
            not structured and len(names) == len(flow.steps) and names)):
        match = (snapshot["complete_single_subflow"] and snapshot["error_count"] == 0
                 and [r["action"] for r in snapshot["actions"]] == names)
        gates["designer"] = "visible_sequence_matches" if match else "visible_mismatch"
    repairs = []
    for gate, advice in (
        ("planning", "Supply missing requirements and acceptance criteria."),
        ("schema", "Resolve exact identities and inspect documented fields before binding."),
        ("dataflow", "Review producer order, branch scope and variable references."),
        ("structure", "Review block nesting and native block support."),
        ("designer", "Compare the current inventory with the planned order before edits.")):
        if gates[gate] in {"failed", "incomplete", "visible_mismatch", "requires_review",
                            "manual_native_verification"}:
            repairs.append(dict(gate=gate, finding=gates[gate], proposal=advice,
                                verification="Repeat the review after correction."))
    return dict(gates=gates, analysis=analysis, draft_sequence=sequence, routes=routes, route_counts=dict(Counter(
        r["route"] for r in routes)), schema_issues=issues, unresolved=unresolved,
        inspection_needed=pending, repair_preview=repairs, writes_performed=False,
        execution_authorized=False)

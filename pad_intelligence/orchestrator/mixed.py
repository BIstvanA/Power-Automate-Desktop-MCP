"""Compile explicit native labels and execute through the supervised editor."""
from pad_intelligence.models import FlowSpec
from pad_intelligence.planning.review import draft_sequence
from pad_intelligence.planning.structure import analyze
from pad_mcp.authoring import fail, valid_flow_name
from pad_mcp.models import StrictModel
from pad_mcp.semantic import catalog


class MixedDraft(FlowSpec):
    save_draft: bool = True
    verify_persistence: bool = False

    @property
    def actions(self):
        return self.steps


class Comparison(StrictModel):
    first: str
    operator: str
    second: str


def compile_conjunction(spec, step_id, comparisons, kb):
    """Lower an If-only conjunction to short-circuit nested If blocks."""
    from pad_intelligence.models import ParameterValue
    steps = [step.model_copy(deep=True) for step in spec.steps]
    index = next((i for i, step in enumerate(steps) if step.step_id == step_id), None)
    if index is None or steps[index].automation_id != "LanguageConstructs.If":
        fail("IF_REQUIRED", "Choose an exact If node.")
    target = steps[index]
    children = [step for step in steps if step.parent_id == step_id]
    if (target.parameters or target.expression or target.expected_outputs or
            any(step.structural_kind in {"else", "else_if"} for step in children)):
        fail("CONJUNCTION_SCOPE_UNSUPPORTED", "Require an unbound If with a true branch only.")
    allocated = {step.step_id for step in steps}
    nested = []
    for position, comparison in enumerate(comparisons):
        node = target if position == 0 else target.model_copy(deep=True)
        if position:
            key = "predicate_" + str(index) + "_" + str(position)
            if key in allocated:
                fail("STEP_ID_CONFLICT", "Generated predicate step ID already exists.")
            node.step_id = key
            node.parent_id = nested[-1].step_id
            node.depends_on = []
        node.parameters = {
            label: ParameterValue(value=value, source="explicit_predicate")
            for label, value in (("First operand", comparison.first),
                                 ("Operator", comparison.operator), ("Second operand", comparison.second))
        }
        nested.append(node)
    for child in children:
        child.parent_id = nested[-1].step_id
    revised = MixedDraft.model_validate({**spec.model_dump(), "steps": [
        step.model_dump() for step in steps[:index] + nested + steps[index+1:]]})
    compile_draft(revised, kb)
    return revised


def compile_draft(spec, kb):
    if (not valid_flow_name(spec.name) or spec.execution_requested or spec.inputs or spec.variables
            or spec.outputs or spec.checkpoints or spec.error_handling != "stop_and_report"
            or any(step.expected_outputs or step.requested_operation for step in spec.steps)):
        fail("UNCOMPILED_REQUIREMENTS", "Use explicit dialog fields and draft-only steps. Output and policy declarations require separate mapping.")
    if spec.verify_persistence and (not spec.save_draft or not spec.name.startswith("MCP_Test_")):
        fail("INVALID_PERSISTENCE_SCOPE", "Reopen requires saving a disposable MCP_Test_ draft.")
    records = catalog(kb)
    sequence = draft_sequence(spec, records, analyze(spec), include_bindings=True)
    if not sequence["available"]:
        fail("DRAFT_MAPPING_REQUIRED", sequence["reason"] + " " + sequence.get("step_id", ""))
    return sequence


def inspect_prefix(editor, hwnd, spec, evidence, count, restore=False):
    author = editor.author
    root, meta, name = author._designer(hwnd, restore, restore)
    if name != spec.name or author._dialog(root) or hwnd in editor.pending:
        fail("TARGET_UNVERIFIED", "Require the exact designer with no pending dialog.")
    state = author._snapshot(root, meta)
    current = author.task_evidence(meta, state)
    if (not state["complete_single_subflow"] or state["error_count"] != 0
            or len(state["actions"]) != state["action_count"]
            or (current != evidence if evidence else bool(count or state["actions"]))):
        fail("TASK_EVIDENCE_CHANGED", "Expected an empty Main or the exact verified native draft.")
    if count and restore:
        if not meta.get("pad_version") or hwnd in author.created or hwnd in author.restored:
            fail("PLAN_EVIDENCE_UNAVAILABLE", "Require known version and draft-only provenance.")
        author.remember_native_draft(meta, state, already_observed=True)
    return dict(hwnd=hwnd, verified_prefix_count=count, evidence=current, state=state)


def insert(editor, hwnd, op, category, evidence):
    result = editor.begin(hwnd, category, op["action_id"], False, True,
                          before_end=op["before_end"], expected_evidence=evidence)
    bindings = op["bindings"]
    if result.get("dialog_open"):
        if op.get("operator") is not None:
            from pad_mcp.discovered import FieldBinding
            fields = [field for field in result["fields"]
                      if field["name"] == "Operator" and field["control_type"] == "ComboBox"]
            if len(fields) != 1:
                fail("OPERATOR_UNVERIFIED", "Require one visible native Operator combo box.")
            binding = FieldBinding(automation_id=fields[0]["automation_id"], name="Operator",
                                   operation="choice", value=op["operator"])
            bindings = [binding, *bindings]
        result = editor.commit(hwnd, bindings, False, True)
    elif bindings or op.get("operator") is not None:
        fail("BINDING_UNVERIFIED", "Action inserted without the required configuration dialog.")
    if not result.get("verified_ui_sequence"):
        fail("INSERT_UNVERIFIED", "Native placement or sequence did not match.")
    return result["after"]

"""Conservative lexical scopes for planned blocks. Never generates UI actions."""
import re

BLOCKS = {"if", "else", "else_if", "switch", "case", "loop", "for_each", "while",
          "try", "catch", "subflow"}
BRANCHES = {"else": "if", "else_if": "if", "case": "switch", "catch": "try"}


def analyze(flow):
    structural, dataflow, warnings = [], [], []
    kinds, paths, children = {}, {}, {}
    root = [*flow.inputs, *(v.name for v in flow.variables)]
    variables = {(): {name.casefold() for name in root}}
    if len(variables[()]) != len(root):
        dataflow.append("duplicate_root_variable")
    stack = []
    outline = []
    for step in flow.steps:
        key, parent, kind = step.step_id, step.parent_id, step.structural_kind
        if parent and (parent not in stack or kinds.get(parent) not in BLOCKS):
            structural.append(f"{key}:invalid_parent")
            continue
        stack = stack[:stack.index(parent)+1] if parent else []
        if kind and kind not in BLOCKS | {"break", "continue"}:
            structural.append(f"{key}:unknown_structure")
        if kind in BRANCHES and kinds.get(parent) != BRANCHES[kind]:
            structural.append(f"{key}:invalid_branch")
        siblings = children.setdefault(parent, [])
        if siblings and siblings[-1] in {"catch", "else"}:
            structural.append(f"{key}:after_terminal_branch")
        if kinds.get(parent) == "switch" and kind != "case":
            structural.append(f"{key}:expected_case")
        if kind == "subflow" and parent:
            structural.append(f"{key}:nested_subflow")
        if kind in {"continue", "break"} and not any(
                kinds[k] in {"loop", "for_each", "while"} for k in stack):
            structural.append(f"{key}:outside_loop")
        required = {
            "if": {"First operand", "Second operand"},
            "else_if": {"First operand", "Second operand"},
            "while": {"First operand", "Second operand"},
            "case": {"Value to compare"},
            "switch": {"Value to check"},
            "for_each": {"Value to iterate"},
        }.get(kind)
        if required and not required <= step.parameters.keys() and not (step.expression or "").strip():
            structural.append(f"{key}:missing_expression")
        if siblings and siblings[-1] == "else_if" and kind not in {"else_if", "else"}:
            structural.append(f"{key}:expected_alternate_branch")
        path = tuple(stack)
        # Alternate branches cannot read values defined only on the success path.
        scope = path[:-1] if kind in BRANCHES else path
        accessible = scope
        for i, ancestor in enumerate(scope):
            if kinds[ancestor] in BRANCHES:
                accessible = accessible[:i-1] + (None,) + accessible[i:]
        if any(dep not in paths or scope[:len(paths[dep])] != paths[dep]
               or (paths[dep] and accessible[len(paths[dep])-1] is None)
               for dep in step.depends_on):
            dataflow.append(f"{key}:dependency_out_of_scope")
        visible = variables[scope]
        texts = [step.expression or "", *(v.value for v in step.parameters.values()
                                         if isinstance(v.value, str))]
        for value in texts:
            literal = value.replace("%%", "")
            pattern = r"%([A-Za-z][A-Za-z0-9_]*)%"
            if any(name.casefold() not in visible for name in re.findall(pattern, literal)):
                dataflow.append(f"{key}:undefined_variable")
            if "%" in re.sub(pattern, "", literal):
                warnings.append(f"{key}:expression_requires_review")
        siblings.append(kind)
        paths[key], kinds[key] = path, kind
        outline.append(dict(step_id=key, parent_id=parent, kind=kind or "action", depth=len(path)))
        if kind in BLOCKS:
            stack.append(key)
            variables[tuple(stack)] = visible.copy()
        outputs = list(step.expected_outputs)
        if step.automation_id == "LanguageConstructs.Assign" and "variable" in step.parameters:
            outputs.append(str(step.parameters["variable"].value))
        variables[tuple(stack)].update(name.casefold() for name in outputs)
    for key, kind in kinds.items():
        if kind in BLOCKS and not children.get(key):
            structural.append(f"{key}:empty_block")
    if any(name.casefold() not in variables[()] for name in flow.outputs):
        dataflow.append("undefined_flow_output")
    return dict(outline=outline, structural_errors=structural, dataflow_errors=dataflow,
                warnings=warnings, native_structure_verified=False)

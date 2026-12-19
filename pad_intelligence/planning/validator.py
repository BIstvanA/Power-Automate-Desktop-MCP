"""Workflow graph validation; PAD-native validation remains authoritative."""
from collections import defaultdict, deque


def validate_flow(flow) -> dict:
    errors, warnings = [], []
    steps = list(flow.steps)
    ids = [step.step_id for step in steps]
    if len(ids) != len(set(ids)):
        errors.append("Duplicate operation identifiers.")
    known = set(ids)
    positions = {step_id: i for i, step_id in enumerate(ids)}
    graph = defaultdict(list)
    indegree = {step_id: 0 for step_id in ids}
    for step in steps:
        if len(step.depends_on) != len(set(step.depends_on)):
            errors.append(f"{step.step_id}: duplicate dependencies.")
        for dependency in step.depends_on:
            if dependency == step.step_id:
                errors.append(f"{step.step_id}: self-dependency.")
            elif dependency not in known:
                errors.append(f"{step.step_id}: unknown dependency {dependency}.")
            else:
                graph[dependency].append(step.step_id)
                indegree[step.step_id] += 1
                if positions[dependency] >= positions[step.step_id]:
                    errors.append(f"{step.step_id}: dependency {dependency} is ordered after its consumer.")
        if step.structural_kind:
            warnings.append(f"{step.step_id}: structural block '{step.structural_kind}' requires native authoring support.")
        if not step.action_id or not step.automation_id:
            warnings.append(f"{step.step_id}: action identity unresolved.")
        if step.schema_status != "documented":
            warnings.append(f"{step.step_id}: parameter schema requires inspection.")
    queue = deque(key for key, degree in indegree.items() if degree == 0)
    visited = 0
    while queue:
        node = queue.popleft()
        visited += 1
        for consumer in graph[node]:
            indegree[consumer] -= 1
            if indegree[consumer] == 0:
                queue.append(consumer)
    if visited != len(ids):
        errors.append("Dependency graph contains a cycle.")
    return {"ok": not errors, "errors": errors, "warnings": warnings,
            "step_count": len(steps), "native_pad_validation": "not_performed",
            "readiness": "plan_structurally_valid" if not errors else "plan_structurally_invalid"}

"""Intent-preserving operation decomposition and candidate mapping."""
from __future__ import annotations
import re
from pad_intelligence.models import FlowSpec, FlowStep, RequestedOperation, ParameterValue, RiskLevel, TaskRequest, ActionLifecycle


_FILE_PATTERNS = (
    ("create_folder", r"\b(?:create|make|new)\s+(?:a\s+)?folder\b", "Create a folder", "Create folder"),
    ("archive_files", r"\barchive\s+(?:(?:the|all|selected)\s+)?(?:files?|documents?)\b|\barchive\s+(?:them|those|these)\b", "Archive files", "Archive files"),
    ("copy_files", r"\bcopy\s+(?:(?:the|all|selected)\s+)?files?\b|\bcopy\s+(?:them|those|these)\b", "Copy files", "Copy file"),
    ("move_files", r"\b(?:move|transfer)\s+(?:(?:the|all|selected)\s+)?files?\b|\b(?:move|transfer)\s+(?:them|those|these)\b", "Move files", "Move file"),
    ("delete_files", r"\b(?:delete|remove)\s+(?:(?:the|all|selected)\s+)?files?\b|\b(?:delete|remove)\s+(?:them|those|these)\b", "Delete files", "Delete file"),
    ("rename_files", r"\brename\s+(?:(?:the|all|selected)\s+)?files?\b|\brename\s+(?:them|those|these)\b", "Rename files", "Rename file"),
    ("read_files", r"\bread\s+(?:the\s+)?(?:contents?\s+of\s+)?files?\b", "Read files", "Read text from file"),
    ("list_files", r"\b(?:list|get|find|retrieve)\s+(?:all\s+)?(?:the\s+)?(?:(?:csv|text|excel|xlsx|pdf)\s+)?files?\b", "List files", "Get files in folder"),
)


class FlowArchitectAgent:
    def decompose(self, task: TaskRequest) -> list[RequestedOperation]:
        if getattr(task, "operations", None):
            return task.operations
        request = task.request
        matches = []
        for operation_id, pattern, purpose, query in _FILE_PATTERNS:
            for match in re.finditer(pattern, request, re.IGNORECASE):
                matches.append((match.start(), operation_id, purpose, query))
        matches.sort(key=lambda item: (item[0], item[1]))
        has_bulk_mutation = bool(re.search(r"\b(?:all|each|every)\b", request, re.IGNORECASE)
                                 and re.search(r"\b(?:move|copy|delete|rename)\b", request, re.IGNORECASE))
        if not matches and re.search(r"\b(files?|folders?)\b", request, re.IGNORECASE):
            return [RequestedOperation(
                operation_id="clarify_file_operation", purpose="Clarify the requested file operation",
                action_semantics="ambiguous_file_operation", risk_class=RiskLevel.NORMAL,
                unresolved_information=["Whether to list, read, copy, move, rename, delete, archive, or create a folder"],
            )]
        operations, seen = [], set()
        for _, operation_id, purpose, query in matches:
            if operation_id in seen:
                continue
            seen.add(operation_id)
            risk = RiskLevel.HIGH if operation_id == "delete_files" else (
                RiskLevel.NORMAL if operation_id in {"move_files", "copy_files", "rename_files", "archive_files"} else RiskLevel.LOW
            )
            outputs = {"create_folder": ["DestinationFolder"], "list_files": ["SourceFiles"],
                       "read_files": ["FileContents"]}.get(operation_id, [])
            operations.append(RequestedOperation(
                operation_id=operation_id, purpose=purpose, action_semantics=query,
                expected_outputs=outputs, risk_class=risk, required_capabilities=["file_system"],
            ))
        ids = {op.operation_id for op in operations}
        consumer = next((op for op in operations if op.operation_id in {
            "move_files", "copy_files", "delete_files", "rename_files", "archive_files"
        }), None)
        if consumer:
            if "list_files" in ids:
                consumer.depends_on.append("iterate_files" if has_bulk_mutation else "list_files")
            if "create_folder" in ids and re.search(r"\b(?:new|destination)\s+folder\b", request, re.IGNORECASE):
                consumer.depends_on.append("create_folder")
        if has_bulk_mutation and "list_files" in ids and consumer:
            operations.append(RequestedOperation(
                operation_id="iterate_files", purpose="Iterate over the selected files",
                action_semantics="For each file", depends_on=["list_files"],
                risk_class=consumer.risk_class, required_capabilities=["flow_control"],
                structural_kind="loop",
                unresolved_information=["PAD-native loop body and end-block insertion must be supported and validated"],
            ))
        if not operations:
            operations = [RequestedOperation(
                operation_id="resolve_requested_action", purpose=f"Resolve requested operation: {request}",
                action_semantics=request, unresolved_information=["Operation decomposition needs clarification"],
            )]
        ordered, pending = [], list(operations)
        while pending:
            completed = {item.operation_id for item in ordered}
            ready = next((op for op in pending if all(dep in completed for dep in op.depends_on)), None)
            if ready is None:
                raise ValueError("Operation dependency graph contains a missing dependency or cycle.")
            ordered.append(ready)
            pending.remove(ready)
        return ordered

    @staticmethod
    def _candidate(result: dict, operation: RequestedOperation, *, operation_specific: bool):
        candidates = result.get("candidates", []) if result.get("ok") else []
        if not candidates:
            return None, []
        if operation_specific:
            return candidates[0], candidates[1:6]
        query = set(re.findall(r"[a-z0-9]+", operation.action_semantics.casefold()))
        ranked = []
        for candidate in candidates:
            name = set(re.findall(r"[a-z0-9]+", str(candidate.get("display_name", "")).casefold()))
            description = set(re.findall(r"[a-z0-9]+", str(candidate.get("description", "")).casefold()))
            overlap = len(query & (name | description))
            if overlap:
                ranked.append((overlap / max(1, len(query)), candidate))
        ranked.sort(key=lambda pair: (-pair[0], -float(pair[1].get("confidence", 0)), pair[1].get("action_id", "")))
        if not ranked:
            return None, candidates[:5]
        return ranked[0][1], [item[1] for item in ranked[1:6]]

    @staticmethod
    def _parameter_values(operation: RequestedOperation) -> dict[str, ParameterValue]:
        values = {}
        for name, value in operation.inputs.items():
            if isinstance(value, dict) and "value" in value and "source" in value:
                values[name] = ParameterValue.model_validate(value)
            else:
                values[name] = ParameterValue(value=value, source="structured_operation_input")
        return values

    def draft(self, task: TaskRequest, discovery: dict) -> FlowSpec:
        operations = discovery.get("operations") or self.decompose(task)
        by_operation = discovery.get("by_operation", {})
        steps, notes = [], [
            "Candidate ranking is lexical and is not semantic confidence.",
            "Action identity must be revalidated against the authoritative KB before native authoring.",
        ]
        for operation in operations:
            if operation.structural_kind:
                steps.append(FlowStep(
                    step_id=operation.operation_id, purpose=operation.purpose,
                    requested_operation=operation, expected_outputs=operation.expected_outputs,
                    depends_on=operation.depends_on, structural_kind=operation.structural_kind,
                    lifecycle=ActionLifecycle.UNRESOLVED, next_action="manual_structural_authoring",
                    limitations=["Structural PAD block authoring is not verified by the current native authoring API."],
                ))
                continue
            operation_specific = operation.operation_id in by_operation
            result = by_operation.get(operation.operation_id, discovery)
            candidate, alternatives = self._candidate(result, operation, operation_specific=operation_specific)
            if candidate is None:
                steps.append(FlowStep(
                    step_id=operation.operation_id, purpose=operation.purpose,
                    requested_operation=operation, parameters=self._parameter_values(operation),
                    expected_outputs=operation.expected_outputs,
                    depends_on=operation.depends_on, lifecycle=ActionLifecycle.UNRESOLVED,
                    next_action="resolve_identity",
                    limitations=["No matching catalogue candidate; requested operation preserved."],
                ))
                continue
            steps.append(FlowStep(
                step_id=operation.operation_id, purpose=operation.purpose,
                requested_operation=operation, parameters=self._parameter_values(operation),
                action_id=candidate.get("action_id"),
                automation_id=candidate.get("automation_id"), display_name=candidate.get("display_name"),
                category=candidate.get("category"),
                selection_reason="; ".join(candidate.get("match_reason", [])),
                schema_status=candidate.get("schema_status", "unknown"),
                execution_status="untrusted_discovery_metadata",
                expected_outputs=operation.expected_outputs, depends_on=operation.depends_on,
                lifecycle=ActionLifecycle.CANDIDATE, candidate_alternatives=alternatives,
                next_action="inspect_native_action" if candidate.get("schema_status") != "documented" else "validate_identity",
                limitations=list(candidate.get("limitations", [])),
            ))
        risk = max((op.risk_class for op in operations), key=lambda value: list(RiskLevel).index(value), default=RiskLevel.LOW)
        if any(step.structural_kind for step in steps):
            notes.append("Structural blocks are retained but are not claimed authorable by the current flat-action API.")
        if any(step.lifecycle == ActionLifecycle.UNRESOLVED for step in steps):
            notes.append("Unresolved requested operations remain in the graph; no action was silently substituted or discarded.")
        return FlowSpec(
            name=getattr(task, "flow_name", None) or "PAD_Intelligence_Draft",
            objective=task.request, inputs=getattr(task, "context", {}),
            steps=steps, execution_requested=task.execution_requested, risk_level=risk, notes=notes,
        )

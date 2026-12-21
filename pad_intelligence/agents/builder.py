"""Progressive strategy resolver; PAD tools remain the only UI authoring backend."""
from dataclasses import dataclass
from typing import Any
from pad_mcp.authoring import ADAPTERS, ActionSpec as NativeActionSpec, FlowSpec as NativeFlowSpec
from pad_intelligence.models import FlowSpec as IntelligenceFlowSpec


@dataclass(frozen=True)
class BuilderCapabilities:
    semantic_adapters: tuple[str, ...] = tuple(ADAPTERS)
    generic_native_authoring: bool = True
    incomplete_drafts: bool = True
    execution_authority: str = "controlled_by_existing_pad_mcp_policy"


class BuilderAgent:
    def capabilities(self) -> BuilderCapabilities:
        return BuilderCapabilities()

    @staticmethod
    def _parameter_value(parameter: Any) -> Any:
        return parameter.value if hasattr(parameter, "value") else parameter

    def resolve_step(self, step) -> dict:
        warnings, values = [], {
            name: self._parameter_value(parameter) for name, parameter in step.parameters.items()
        }
        provenance = {
            name: {"source": getattr(parameter, "source", "unspecified"),
                   "evidence_ref": getattr(parameter, "evidence_ref", None)}
            for name, parameter in step.parameters.items()
        }
        if step.structural_kind or step.parent_id or step.expression:
            return {"step_id": step.step_id, "strategy": "unsupported",
                    "authorable_as_draft": False,
                    "warnings": ["Structural PAD block authoring is not supported by the current flat-action bridge."],
                    "missing_information": [(step.structural_kind or "scoped") + " block authoring"],
                    "next_action": "manual_structural_authoring", "parameters": values, "parameter_provenance": provenance}
        adapter = ADAPTERS.get(step.display_name) if step.display_name else None
        identity_matches = bool(adapter and adapter[1] == step.automation_id)
        if adapter and identity_matches:
            required = set(adapter[2])
            missing = sorted(required - set(values))
            if not step.action_id:
                warnings.append("Authoritative KB action identity is missing; semantic conversion is not authorable yet.")
                missing.append("KB action identity")
            invalid = [key for key, value in values.items() if not isinstance(value, str)]
            if invalid:
                warnings.append("Semantic adapter values must be strings; supplied values are preserved for review.")
                missing.extend(invalid)
            if not missing:
                try:
                    NativeActionSpec(action=step.display_name, parameters=values)
                    return {"step_id": step.step_id, "strategy": "semantic_adapter",
                            "authorable_as_draft": True, "warnings": warnings,
                            "missing_information": [], "action_id": step.action_id,
                            "automation_id": step.automation_id, "parameters": values,
                            "next_action": "review_dry_run", "parameter_provenance": provenance}
                except (TypeError, ValueError) as exc:
                    warnings.append(f"Semantic mapping needs review: {exc}")
                    missing = sorted(required - set(values))
            else:
                warnings.append("Some adapter parameters or authoritative identity are not supplied.")
            return {"step_id": step.step_id, "strategy": "draft_pending_inspection",
                    "authorable_as_draft": True, "warnings": warnings,
                    "missing_information": sorted(set(missing)), "action_id": step.action_id,
                    "automation_id": step.automation_id, "parameters": values,
                    "next_action": "request_missing_value", "parameter_provenance": provenance}
        if adapter and not identity_matches:
            warnings.append("Display name matches a semantic adapter but the automation ID differs; semantic mapping is not used.")
        if not step.action_id or not step.automation_id or not step.category:
            warnings.append("Exact KB action ID, PAD automation ID and category are required for native discovery.")
            return {"step_id": step.step_id, "strategy": "unsupported",
                    "authorable_as_draft": False, "warnings": warnings,
                    "missing_information": ["exact action identity and category"],
                    "action_id": step.action_id, "automation_id": step.automation_id,
                    "parameters": values, "next_action": "resolve_identity", "parameter_provenance": provenance}
        warnings.append("Supplied values are preserved; bind only after live controls are inspected and KB binding checks pass.")
        return {"step_id": step.step_id, "strategy": "discovered_native",
                "authorable_as_draft": True, "warnings": warnings,
                "missing_information": list(step.requested_operation.unresolved_information)
                    if step.requested_operation else [],
                "action_id": step.action_id, "automation_id": step.automation_id,
                "category": step.category, "parameters": values, "parameter_provenance": provenance,
                "next_action": "inspect_native_action"}

    def plan_authoring(self, flow: IntelligenceFlowSpec) -> dict:
        resolved = [self.resolve_step(step) for step in flow.steps]
        unsupported = [item["step_id"] for item in resolved if item["strategy"] == "unsupported"]
        return {"ok": True, "mode": "progressive_existing_pad_mcp_tools",
                "steps": resolved, "step_count": len(resolved),
                "unsupported_steps": unsupported, "writes_performed": False,
                "execution_performed": False,
                "note": "Per-step routing only. Native UI mutation remains in existing PAD MCP tools."}

    def to_native_spec(self, flow: IntelligenceFlowSpec, *, save_draft: bool = True) -> NativeFlowSpec:
        resolved = [self.resolve_step(step) for step in flow.steps]
        if not flow.steps:
            raise ValueError("The intelligence flow has no steps.")
        if any(item["strategy"] != "semantic_adapter" for item in resolved):
            raise ValueError("This plan contains discovered, structural or incomplete actions. Use progressive per-step authoring.")
        if any(step.depends_on for step in flow.steps):
            raise ValueError("The legacy semantic FlowSpec cannot preserve workflow dependencies.")
        if flow.inputs or flow.outputs:
            raise ValueError("The legacy semantic FlowSpec cannot preserve flow inputs or outputs.")
        if flow.variables or flow.error_handling != "stop_and_report" or flow.checkpoints:
            raise ValueError("The legacy semantic FlowSpec cannot preserve variables, error policies or checkpoints.")
        for step in flow.steps:
            operation = step.requested_operation
            if step.expected_outputs or (operation and (
                operation.inputs or operation.constraints or operation.conditions
                or operation.unresolved_information or operation.structural_kind
            )):
                raise ValueError(f"The legacy semantic FlowSpec cannot preserve all semantics for {step.step_id}.")
        actions = [NativeActionSpec(action=step.display_name, parameters=item["parameters"])
                   for step, item in zip(flow.steps, resolved)]
        return NativeFlowSpec(name=flow.name, actions=actions, save_draft=save_draft)

"""Quality aggregation for workflow intent; never grants native execution."""
from pad_intelligence.models import FlowSpec


class QualityRecoveryAgent:
    def validate_plan(self, flow: FlowSpec) -> dict:
        ids = {step.step_id for step in flow.steps}
        dependency_errors = [f"{step.step_id}: missing dependency {dep}"
            for step in flow.steps for dep in step.depends_on if dep not in ids]
        unresolved = [step.step_id for step in flow.steps if not step.action_id or not step.automation_id]
        unknown_schema = [step.step_id for step in flow.steps if step.schema_status != "documented"]
        structural = [step.step_id for step in flow.steps if step.structural_kind]
        return {"ok": not dependency_errors, "dependency_errors": dependency_errors,
                "steps_needing_inspection": unknown_schema, "unresolved_identities": unresolved,
                "unsupported_structural_blocks": structural,
                "execution_permitted_by_this_validator": False}

    def classify_error(self, code: str | None, message: str) -> dict:
        text = f"{code or ''} {message}".casefold()
        groups = {"timeout": ("timeout", "timed out"), "schema": ("schema", "parameter", "field"),
                  "discovery": ("not found", "catalog", "action"), "ui": ("window", "control", "uia"),
                  "identity": ("identity", "automation id", "stale")}
        category = next((name for name, tokens in groups.items()
                         if any(token in text for token in tokens)), "unknown")
        return {"category": category, "retry_recommended": False,
                "retry_note": "Inspect current PAD state and idempotency before any retry; no automatic retry is authorized."}

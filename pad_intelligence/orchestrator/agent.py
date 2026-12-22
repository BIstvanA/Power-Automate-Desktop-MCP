"""Skill-driven orchestration over existing PAD discovery and authoring."""
from __future__ import annotations
from uuid import uuid4
from pad_intelligence.models import TaskRequest, TaskPlan, RequestedOperation, FlowSpec
from pad_intelligence.agents.discovery import DiscoveryAgent
from pad_intelligence.agents.architect import FlowArchitectAgent
from pad_intelligence.agents.builder import BuilderAgent
from pad_intelligence.agents.quality import QualityRecoveryAgent
from pad_intelligence.planning.validator import validate_flow
from pad_intelligence.orchestrator.state import TaskState
from pad_intelligence.skills.dispatcher import SkillDispatcher
from pad_intelligence.skills.contracts import SkillContext
from pad_intelligence.recovery.policy import decide_retry
from pad_intelligence.orchestrator.registry import TaskRegistry


CORE_SKILLS = (
    "task-analyzer", "action-discovery", "flow-planner", "flow-validator",
    "authoring-strategy", "native-inspection-coordinator", "recovery-advisor", "evidence-reporter",
)


class PADOrchestrator:
    name = "PAD Orchestrator"

    def __init__(self, discovery=None, architect=None, builder=None, quality=None, skill_dispatcher=None):
        self.discovery = discovery or DiscoveryAgent()
        self.architect = architect or FlowArchitectAgent()
        self.builder = builder or BuilderAgent()
        self.quality = quality or QualityRecoveryAgent()
        self.skills = skill_dispatcher or SkillDispatcher()
        self._register_handlers()
        self.core_skills = [manifest.name for manifest in self.skills.registry.resolve(CORE_SKILLS)]
        self.registry = TaskRegistry()

    def _register_handlers(self):
        handlers = {
            "task-analyzer": self._skill_analyze, "action-discovery": self._skill_discover,
            "flow-planner": self._skill_plan, "flow-validator": self._skill_validate,
            "authoring-strategy": self._skill_author,
            "native-inspection-coordinator": self._skill_inspection,
            "recovery-advisor": self._skill_recovery, "evidence-reporter": self._skill_evidence,
        }
        manifests = self.skills.registry.discover()
        for name, handler in handlers.items():
            if name in manifests and name not in self.skills.handlers:
                self.skills.register(name, handler)

    def _skill_analyze(self, context):
        task = TaskRequest.model_validate(context.data["task"])
        return {"operations": [op.model_dump(mode="json") for op in self.architect.decompose(task)]}

    def _skill_discover(self, context):
        task = TaskRequest.model_validate(context.data["task"])
        by_operation, flattened = {}, []
        for operation in context.data["operations"]:
            if operation.get("structural_kind"):
                by_operation[operation["operation_id"]] = {"ok": True, "candidates": []}
                continue
            result = self.discovery.discover(operation["action_semantics"],
                pad_version=task.pad_version, limit=context.data["candidate_limit"])
            by_operation[operation["operation_id"]] = result
            flattened.extend(result.get("candidates", []))
        return {"by_operation": by_operation, "candidates": flattened}

    def _skill_plan(self, context):
        task = TaskRequest.model_validate(context.data["task"])
        operations = [RequestedOperation.model_validate(item) for item in context.data["operations"]]
        return self.architect.draft(task, {
            "operations": operations, "by_operation": context.data["discoveries"]["by_operation"],
        }).model_dump(mode="json")

    def _skill_validate(self, context):
        flow = FlowSpec.model_validate(context.data["flow"])
        return {"structural": validate_flow(flow), "quality": self.quality.validate_plan(flow)}

    def _skill_author(self, context):
        return self.builder.plan_authoring(FlowSpec.model_validate(context.data["flow"]))

    def _skill_inspection(self, context):
        steps = [step for step in context.data["authoring"]["steps"] if step["strategy"] == "discovered_native"]
        return {"applicable": bool(steps), "steps": [{
            "step_id": step["step_id"],
            "next_tools": ["pad_begin_discovered_action", "pad_inspect_action_dialog", "pad_commit_discovered_action"],
            "required": ["exact action_id", "category", "live dialog inspection", "KB-approved field bindings"],
        } for step in steps], "side_effects": "none"}

    def _skill_recovery(self, context):
        findings = context.data.get("findings", [])
        if not findings:
            return {"applicable": False, "decision": "no_recovery_required", "automatic_retry": False}
        decision = decide_retry(transient=False, idempotent=False, attempt=0)
        return {"applicable": True, "decision": "inspect_native_state_before_recovery",
                "retry": decision.__dict__, "findings": findings, "automatic_retry": False}

    def _skill_evidence(self, context):
        return {"catalogue_evidence": context.data.get("catalogue_evidence", {}),
                "operation_count": len(context.data.get("operations", [])),
                "candidate_count": len(context.data.get("candidates", [])),
                "native_validation": "not_performed", "live_pad_evidence": "not_performed"}

    def _run_skill(self, name, task, data):
        return self.skills.run(name, SkillContext(request=task.request, data=data))

    def plan(self, task: TaskRequest, *, candidate_limit: int = 20,
             task_id: str | None = None) -> TaskPlan:
        canonical = f"{task.flow_name or ''}\n{task.request}"
        existing_record = None
        if task_id:
            existing = self.registry.get(task_id)
            if existing and existing["state"].canonical_request == canonical:
                existing_record = existing
                state = existing["state"]
                state.plan_revision += 1
            else:
                state = TaskState(task_id=str(uuid4()), canonical_request=canonical)
        else:
            equivalent = self.registry.find_equivalent(canonical)
            if equivalent:
                existing_record = equivalent
                state = equivalent["state"]
                state.plan_revision += 1
            else:
                state = TaskState(task_id=str(uuid4()), canonical_request=canonical)
        state.record("discover", "Analyze requested operations and discover each operation independently.")
        lifecycle, data = [], {"task": task.model_dump(mode="json"), "candidate_limit": candidate_limit}
        for name in self.core_skills:
            if name == "task-analyzer":
                result = self._run_skill(name, task, data)
                if result.ok: data["operations"] = result.data["operations"]
            elif name == "action-discovery":
                result = self._run_skill(name, task, data)
                if result.ok: data["discoveries"] = result.data
            elif name == "flow-planner":
                result = self._run_skill(name, task, data)
                if result.ok: data["flow"] = result.data
            elif name == "flow-validator":
                result = self._run_skill(name, task, data)
                if result.ok: data["validation"] = result.data
            elif name == "authoring-strategy":
                result = self._run_skill(name, task, data)
                if result.ok: data["authoring"] = result.data
            elif name == "native-inspection-coordinator":
                result = self._run_skill(name, task, data)
                if result.ok: data["inspection"] = result.data
            elif name == "recovery-advisor":
                errors = data.get("validation", {}).get("structural", {}).get("errors", [])
                result = self._run_skill(name, task, {**data, "findings": errors})
                if result.ok: data["recovery"] = result.data
            else:
                result = self._run_skill(name, task, {
                    **data, "catalogue_evidence": data.get("discoveries", {}).get("by_operation", {}),
                    "candidates": data.get("discoveries", {}).get("candidates", []),
                })
                if result.ok: data["evidence"] = result.data
            lifecycle.append({"name": name, "requested": True, "registered": True, "available": True,
                              "invoked": True, "completed": result.ok, "failed": not result.ok,
                              "errors": result.errors})
        flow = FlowSpec.model_validate(data["flow"])
        validation, authoring, discoveries = data["validation"], data["authoring"], data["discoveries"]
        structural, quality = validation["structural"], validation["quality"]
        unresolved = [step.step_id for step in flow.steps
                      if step.lifecycle.value == "unresolved" or not step.action_id
                      or not step.automation_id or step.structural_kind]
        unresolved = sorted(set(unresolved) | set(authoring["unsupported_steps"]))
        state.pending_operations = [step.step_id for step in flow.steps]
        state.unresolved_information = [
            item for step in flow.steps
            for item in (step.requested_operation.unresolved_information if step.requested_operation else [])
        ]
        state.validation_evidence.append(structural)
        state.record("validated", "Per-operation discovery, planning and quality validation completed.")
        blockers = list(structural["errors"])
        warnings = list(structural["warnings"])
        warnings.extend(quality.get("steps_needing_inspection", []))
        for operation_id, result in discoveries["by_operation"].items():
            if not result.get("ok"):
                warnings.append(f"{operation_id}: discovery unavailable: {result.get('error', 'unknown error')}")
        if unresolved:
            warnings.append("Unresolved operations are preserved in the plan and cannot be authored yet.")
        readiness = ("plan_structurally_invalid" if blockers else "plan_incomplete" if unresolved else
                     "ready_for_inspection" if any(item["strategy"] == "discovered_native" for item in authoring["steps"])
                     else "ready_for_dry_run")
        report = {
            "structural_errors": structural["errors"], "structural_warnings": structural["warnings"],
            "quality_findings": quality, "unsupported_capabilities": authoring["unsupported_steps"],
            "missing_parameters": [item for item in authoring["steps"] if item["missing_information"]],
            "unresolved_identities": [step.step_id for step in flow.steps if not step.action_id or not step.automation_id],
            "missing_inspection": [item["step_id"] for item in authoring["steps"] if item["strategy"] == "discovered_native"],
            "dataflow_errors": [], "risk_warnings": ["Risk classification is not permission to perform an operation."]
                if flow.risk_level.value != "low" else [],
            "authoring_limitations": warnings,
            "execution_limitations": ["Planning never grants execution eligibility or authorization."],
            "recommended_next_actions": [item["next_action"] for item in authoring["steps"]],
        }
        task_plan = TaskPlan(
            objective=task.request, risk_level=flow.risk_level,
            selected_skills=[item["name"] for item in lifecycle if item["completed"]],
            flow=flow, discovery=discoveries.get("candidates", []), blockers=blockers,
            assumptions=["Lexical candidate scores are not semantic confidence."],
            requires_user_input=bool(unresolved or report["missing_parameters"]),
            validation_report=report, skill_lifecycle=lifecycle, readiness=readiness,
            authoring_report=authoring,
            task_state={"task_id": state.task_id, "plan_revision": state.plan_revision,
                "phase": state.phase, "completed_operations": state.completed_operations,
                "pending_operations": state.pending_operations, "failed_operations": state.failed_operations,
                "unresolved_information": state.unresolved_information,
                "current_authoring_strategy": "per_step", "native_checkpoint": None,
                "validation_evidence": state.validation_evidence,
                "recovery_history": state.recovery_history, "events": state.events},
        )
        state.plan_hash = self.registry.plan_hash(task_plan.model_dump(mode="json"))
        state.lifecycle = ("NEEDS_INPUT" if task_plan.requires_user_input else
                           "BLOCKED" if blockers else "READY")
        state.current_operation = next((step.step_id for step in flow.steps
                                       if step.step_id not in state.verified_completed_steps), None)
        if existing_record is None:
            record = self.registry.create(canonical, task_plan.model_dump(mode="json"))
            state.task_id = record["state"].task_id
            record["state"].canonical_request = canonical
            record["state"].plan_revision = state.plan_revision
            record["state"].plan_hash = state.plan_hash
            record["state"].lifecycle = state.lifecycle
            record["state"].phase = state.phase
            record["state"].current_operation = state.current_operation
            record["state"].pending_operations = state.pending_operations
            record["state"].unresolved_information = state.unresolved_information
            record["state"].validation_evidence = state.validation_evidence
            record["state"].recovery_history = state.recovery_history
            record["state"].events = state.events
            state = record["state"]
        else:
            existing_record["compiled"] = task_plan.model_dump(mode="json")
            state.plan_hash = self.registry.plan_hash(existing_record["compiled"])
            state.lifecycle = ("NEEDS_INPUT" if task_plan.requires_user_input else
                               "BLOCKED" if blockers else "READY")
            state.pending_operations = [step.step_id for step in flow.steps]
            state.unresolved_information = [
                item for step in flow.steps
                for item in (step.requested_operation.unresolved_information if step.requested_operation else [])
            ]
        task_plan.task_state["task_id"] = state.task_id
        task_plan.task_state["plan_revision"] = state.plan_revision
        return task_plan

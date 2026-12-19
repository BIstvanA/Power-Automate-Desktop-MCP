"""Typed PAD Intelligence contracts. Models describe intent/evidence, never PAD authority."""
from __future__ import annotations
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any
from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)


class ActionLifecycle(StrEnum):
    REQUESTED="requested"
    UNRESOLVED="unresolved"
    CANDIDATE="candidate"
    DISCOVERED="discovered"
    INSPECTED="inspected"
    CONFIGURED="configured"
    VALIDATED="validated"
    AUTHORED="authored"
    VERIFIED="verified"
    SAVED="saved"
    EXECUTED="executed"
    RESULT_VERIFIED="result_verified"
    FAILED="failed"
    BLOCKED="blocked"


class EvidenceStatus(StrEnum):
    OBSERVED="observed"
    REVIEWED="reviewed"
    VERIFIED="verified"


class RiskLevel(StrEnum):
    LOW="low"
    NORMAL="normal"
    HIGH="high"


class ParameterValue(StrictModel):
    value: Any
    source: str = Field(min_length=1, max_length=128)
    evidence_ref: str | None = Field(default=None, max_length=512)


class VariableSpec(StrictModel):
    name: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z][A-Za-z0-9_]{0,63}$")
    data_type: str = Field(default="unknown", min_length=1, max_length=64)
    description: str = Field(default="", max_length=1024)
    initial_value: Any = None


class RequestedOperation(StrictModel):
    operation_id: str = Field(min_length=1, max_length=96, pattern=r"^[A-Za-z][A-Za-z0-9_.-]*$")
    purpose: str = Field(min_length=1, max_length=2048)
    action_semantics: str = Field(min_length=1, max_length=256)
    inputs: dict[str, Any] = Field(default_factory=dict)
    expected_outputs: list[str] = Field(default_factory=list, max_length=64)
    depends_on: list[str] = Field(default_factory=list, max_length=200)
    constraints: list[str] = Field(default_factory=list, max_length=64)
    conditions: list[str] = Field(default_factory=list, max_length=64)
    risk_class: RiskLevel = RiskLevel.LOW
    required_capabilities: list[str] = Field(default_factory=list, max_length=64)
    unresolved_information: list[str] = Field(default_factory=list, max_length=64)
    structural_kind: str | None = Field(default=None, max_length=32)

    @model_validator(mode="after")
    def unique_dependencies(self):
        if len(self.depends_on) != len(set(self.depends_on)):
            raise ValueError("Operation dependencies must be unique")
        if self.operation_id in self.depends_on:
            raise ValueError("An operation cannot depend on itself")
        return self


class FlowStep(StrictModel):
    parent_id: str | None = Field(default=None, min_length=1, max_length=96)
    expression: str | None = Field(default=None, min_length=1, max_length=4096)
    step_id: str = Field(min_length=1, max_length=96)
    purpose: str = Field(min_length=1, max_length=2048)
    action_id: str | None = Field(default=None, max_length=256)
    automation_id: str | None = Field(default=None, max_length=512)
    display_name: str | None = Field(default=None, max_length=512)
    category: str | None = Field(default=None, max_length=256)
    selection_reason: str = Field(default="", max_length=2048)
    schema_status: str = Field(default="unknown", max_length=64)
    execution_status: str = Field(default="not_verified_for_execution", max_length=128)
    parameters: dict[str, ParameterValue] = Field(default_factory=dict)
    expected_outputs: list[str] = Field(default_factory=list, max_length=64)
    depends_on: list[str] = Field(default_factory=list, max_length=200)
    lifecycle: ActionLifecycle = ActionLifecycle.REQUESTED
    limitations: list[str] = Field(default_factory=list, max_length=64)
    requested_operation: RequestedOperation | None = None
    candidate_alternatives: list[dict[str, Any]] = Field(default_factory=list, max_length=20)
    structural_kind: str | None = Field(default=None, max_length=32)
    next_action: str = Field(default="resolve_identity", max_length=128)

    @model_validator(mode="after")
    def unique_dependencies(self):
        if len(self.depends_on) != len(set(self.depends_on)):
            raise ValueError("Step dependencies must be unique")
        if self.step_id in self.depends_on:
            raise ValueError("A step cannot depend on itself")
        return self


class FlowSpec(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    objective: str = Field(min_length=1, max_length=4096)
    inputs: dict[str, Any] = Field(default_factory=dict)
    variables: list[VariableSpec] = Field(default_factory=list, max_length=500)
    steps: list[FlowStep] = Field(default_factory=list, max_length=200)
    outputs: list[str] = Field(default_factory=list, max_length=200)
    error_handling: str = Field(default="stop_and_report", max_length=128)
    checkpoints: list[str] = Field(default_factory=list, max_length=200)
    execution_requested: bool = False
    risk_level: RiskLevel = RiskLevel.LOW
    notes: list[str] = Field(default_factory=list, max_length=200)

    @model_validator(mode="after")
    def validate_dependency_graph(self):
        ids = [step.step_id for step in self.steps]
        if len(ids) != len(set(ids)):
            raise ValueError("Flow step IDs must be unique")
        known = set(ids)
        positions = {step_id: index for index, step_id in enumerate(ids)}
        graph = {step.step_id: step.depends_on for step in self.steps}
        for step in self.steps:
            missing = set(step.depends_on) - known
            if missing:
                raise ValueError(f"Unknown dependencies for {step.step_id}: {sorted(missing)}")
            for dependency in step.depends_on:
                if positions[dependency] >= positions[step.step_id]:
                    raise ValueError(f"Dependency {dependency} must appear before {step.step_id}")
        visiting, visited = set(), set()
        def visit(node):
            if node in visiting:
                raise ValueError(f"Circular dependency involving {node}")
            if node in visited:
                return
            visiting.add(node)
            for dependency in graph[node]:
                visit(dependency)
            visiting.remove(node)
            visited.add(node)
        for node in ids:
            visit(node)
        return self


class EvidenceRecord(StrictModel):
    evidence_id: str = Field(min_length=1, max_length=128)
    subject_id: str = Field(min_length=1, max_length=256)
    evidence_type: str = Field(min_length=1, max_length=128)
    source: str = Field(min_length=1, max_length=512)
    status: EvidenceStatus = EvidenceStatus.OBSERVED
    confidence: float = Field(ge=0, le=1)
    pad_version: str | None = Field(default=None, max_length=128)
    summary: str = Field(default="", max_length=2048)
    observed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @model_validator(mode="after")
    def promotion_requires_evidence(self):
        if self.status == EvidenceStatus.VERIFIED and self.confidence < 0.8:
            raise ValueError("Verified evidence requires confidence >= 0.8")
        return self


class TaskRequest(StrictModel):
    request: str = Field(min_length=1, max_length=4096)
    flow_name: str | None = Field(default=None, min_length=1, max_length=80)
    pad_version: str | None = Field(default=None, max_length=128)
    context: dict[str, Any] = Field(default_factory=dict)
    operations: list[RequestedOperation] = Field(default_factory=list, max_length=200)
    execution_requested: bool = False


class TaskPlan(StrictModel):
    objective: str
    risk_level: RiskLevel
    selected_skills: list[str]
    flow: FlowSpec
    discovery: list[dict[str, Any]] = Field(default_factory=list)
    blockers: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    requires_user_input: bool = False
    validation_report: dict[str, Any] = Field(default_factory=dict)
    skill_lifecycle: list[dict[str, Any]] = Field(default_factory=list)
    readiness: str = "planning_completed"
    authoring_report: dict[str, Any] = Field(default_factory=dict)
    task_state: dict[str, Any] = Field(default_factory=dict)

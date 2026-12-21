"""Per-request task progression snapshot; PAD checkpoint authority stays native."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class TaskState:
    task_id: str
    plan_revision: int = 1
    phase: str = "received"
    current_operation: str | None = None
    completed_operations: list[str] = field(default_factory=list)
    pending_operations: list[str] = field(default_factory=list)
    failed_operations: list[str] = field(default_factory=list)
    unresolved_information: list[str] = field(default_factory=list)
    current_authoring_strategy: str | None = None
    native_checkpoint: str | None = None
    validation_evidence: list[dict[str, Any]] = field(default_factory=list)
    recovery_history: list[dict[str, Any]] = field(default_factory=list)
    events: list[dict[str, Any]] = field(default_factory=list)

    def record(self, phase: str, detail: str = "", **metadata) -> None:
        self.phase = phase
        self.events.append({"phase": phase, "detail": detail, "metadata": metadata,
                            "at": datetime.now(timezone.utc).isoformat()})

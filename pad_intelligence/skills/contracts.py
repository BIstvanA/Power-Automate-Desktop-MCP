"""Declarative skill metadata and runtime contracts."""
from __future__ import annotations

from typing import Any
from pydantic import Field, model_validator
from pad_intelligence.models import StrictModel


class SkillManifest(StrictModel):
    name: str = Field(min_length=1, max_length=96, pattern=r"^[a-z][a-z0-9-]*$")
    version: str = Field(default="0.1.0", min_length=1, max_length=32)
    description: str = Field(min_length=1, max_length=1024)
    activation: list[str] = Field(default_factory=list, max_length=32)
    inputs: dict[str, Any] = Field(default_factory=dict)
    outputs: dict[str, Any] = Field(default_factory=dict)
    dependencies: list[str] = Field(default_factory=list)
    required_tools: list[str] = Field(default_factory=list)
    implementation: str = Field(default="instruction_only", max_length=64)
    capability_status: str = Field(default="scaffolded", max_length=64)
    limitations: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_dependencies(self):
        if len(self.dependencies) != len(set(self.dependencies)):
            raise ValueError("Skill dependencies must be unique")
        if self.name in self.dependencies:
            raise ValueError("A skill cannot depend on itself")
        return self


class SkillContext(StrictModel):
    request: str = Field(min_length=1, max_length=4096)
    data: dict[str, Any] = Field(default_factory=dict)


class SkillResult(StrictModel):
    skill: str
    ok: bool
    data: dict[str, Any] = Field(default_factory=dict)
    limitations: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)

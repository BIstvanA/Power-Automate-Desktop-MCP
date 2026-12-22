from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from .native_text import validate_native_text

Short = Annotated[str, StringConstraints(min_length=1, max_length=512)]
class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

class Settings(StrictModel):
    mcp_profile: Literal["simple", "expert"] = "simple"
    ui_write_enabled: bool = False
    writable_title_prefixes: list[Short] = Field(default_factory=list, max_length=20)
    semantic_execution_enabled: bool = False
    screenshots_enabled: bool = False
    catalog_persistence_enabled: bool = False
    operation_timeout_seconds: int = Field(default=25, ge=3, le=120)
    persistence_timeout_seconds: int = Field(default=75, ge=25, le=120)
    max_tree_nodes: int = Field(default=500, ge=20, le=3000)
    max_tree_depth: int = Field(default=12, ge=1, le=30)

    @model_validator(mode="after")
    def check_prefixes(self):
        if any(len(x.strip()) < 8 or x != x.strip() for x in self.writable_title_prefixes):
            raise ValueError("Use specific designer title prefixes (at least 8 characters).")
        if self.ui_write_enabled and not self.writable_title_prefixes:
            raise ValueError("An explicit designer title prefix is required for writes.")
        return self

    def can_write(self, title: str, process_name: str) -> bool:
        return (self.ui_write_enabled and process_name.casefold() in
                {"pad.designer.exe", "microsoft.flow.rpa.desktop.designer.exe"}
                and any(title.casefold().startswith(p.casefold()) for p in self.writable_title_prefixes))

class Selector(StrictModel):
    name: Short | None = None
    automation_id: Short | None = None
    control_type: Short | None = None

    @model_validator(mode="after")
    def specific(self):
        if not (self.name or self.automation_id):
            raise ValueError("Selector requires an exact name or automation_id.")
        return self

class ControlRef(StrictModel):
    hwnd: int = Field(gt=0)
    pid: int = Field(gt=0)
    process_created: float = Field(gt=0)
    path: list[int] = Field(max_length=32)
    runtime_id: list[int] = Field(min_length=1, max_length=64)
    name: str = Field(max_length=1024)
    automation_id: str = Field(max_length=1024)
    control_type: str = Field(max_length=128)

    @model_validator(mode="after")
    def valid_path(self):
        if any(i < 0 or i > 10000 for i in self.path):
            raise ValueError("Invalid UIA child index.")
        return self

class Effect(StrictModel):
    selector: Selector
    state: Literal["present", "absent"] = "present"

class UIChange(StrictModel):
    target: ControlRef
    operation: Literal["invoke", "expand", "collapse", "select", "set_text", "double_click", "click", "right_click"]
    text: str | None = Field(default=None, max_length=16384)
    expected: Effect | None = None
    dry_run: bool = True
    confirm: bool = False

    @model_validator(mode="after")
    def check_change(self):
        if (self.operation == "set_text") != (self.text is not None):
            raise ValueError("text is required only for set_text.")
        if self.text is not None:
            validate_native_text(self.text)
        if self.operation in {"invoke", "double_click", "click", "right_click"} and self.expected is None:
            raise ValueError("Activation requires an observable UI postcondition.")
        if not self.dry_run and not self.confirm:
            raise ValueError("Executing a change requires explicit confirm=true.")
        return self

class PadError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code, self.message = code, message

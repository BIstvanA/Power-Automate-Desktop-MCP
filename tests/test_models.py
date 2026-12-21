import pytest
from pydantic import ValidationError
from pad_mcp.models import Settings, Selector, ControlRef, UIChange
from pad_mcp.windows import matches

def ref():
    return ControlRef(hwnd=1,pid=2,process_created=1.5,path=[0],runtime_id=[1,2],name="Field",automation_id="x",control_type="Edit")

def test_default_read_only():
    assert not Settings().can_write("Invoice review", "PAD.Designer.exe")

def test_write_scope():
    s=Settings(ui_write_enabled=True,writable_title_prefixes=["Invoice review"])
    assert s.can_write("Invoice review - Power Automate", "PAD.Designer.exe")
    assert not s.can_write("Production flow", "PAD.Designer.exe")
    assert not s.can_write("Invoice review", "PAD.Console.Host.exe")

def test_reject_ambiguous():
    with pytest.raises(ValidationError): Selector(control_type="Edit")

def test_exact_match():
    assert matches({"name":"Field","control_type":"Edit"},Selector(name="Field"))
    assert not matches({"name":"Other"},Selector(name="Field"))

def test_confirm():
    with pytest.raises(ValidationError): UIChange(target=ref(),operation="set_text",text="x",dry_run=False)

def test_postcondition_required():
    with pytest.raises(ValidationError): UIChange(target=ref(),operation="invoke")

def test_dry_run_default():
    assert UIChange(target=ref(),operation="set_text",text="x").dry_run

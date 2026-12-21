import asyncio
import pytest
from pydantic import ValidationError
from pad_mcp.authoring import ActionSpec, FlowSpec, valid_flow_name, ADAPTERS
from pad_mcp.discovered import FieldBinding
from pad_mcp.library import NativeLibrary

def test_flow_names():
    assert valid_flow_name("Verification")
    assert valid_flow_name("MCP")
    assert valid_flow_name("Invoices 2026")
    assert not valid_flow_name("  ")
    assert not valid_flow_name("x"*81)
    assert not valid_flow_name("a\nb")

def test_wait_bounds():
    assert ActionSpec(action="Wait",parameters={"seconds":"2"}).parameters["seconds"]=="2"
    for v in ("0","61","abc"):
        with pytest.raises(ValidationError):
            ActionSpec(action="Wait",parameters={"seconds":v})

def test_message_timeout():
    x=ActionSpec(action="Display message",parameters={"title":"Test","message":"Done","auto_close_seconds":"2"})
    assert x.parameters["auto_close_seconds"]=="2"
    with pytest.raises(ValidationError):
        ActionSpec(action="Display message",parameters={"title":"Test","message":"Done","auto_close_seconds":"0"})

def test_exact_semantic_fields():
    with pytest.raises(ValidationError):
        ActionSpec(action="Set variable",parameters={"variable":"TestValue"})
    with pytest.raises(ValidationError):
        ActionSpec(action="Generate random number",parameters={"minimum":"10","maximum":"1"})

def test_plan_requires_valid_name():
    with pytest.raises(ValidationError):
        FlowSpec(name=" ",actions=[ActionSpec(action="Wait",parameters={"seconds":"2"})])

def test_discovered_bindings():
    b=FieldBinding(automation_id="EditableTextBox",name="Text",operation="text",value="Test value")
    assert b.value=="Test value"
    literal=FieldBinding(automation_id="EditableTextBox",name="Text",operation="text",value="{ENTER}")
    assert literal.value=="{ENTER}"
    for name,value in [("Password","secret"),("Text","bad\x01text")]:
        with pytest.raises(ValidationError):
            FieldBinding(automation_id="EditableTextBox",name=name,operation="text",value=value)
    with pytest.raises(ValidationError):
        FieldBinding(automation_id="Toggle",name="Option",operation="toggle",value="maybe")

class Node:
    def __init__(self,name,aid,kind="TreeItem",children=(),leaf=False):
        from types import SimpleNamespace
        self.element_info=SimpleNamespace(name=name,automation_id=aid,control_type=kind)
        self._children=list(children)
        self._leaf=leaf
        self.iface_expand_collapse=SimpleNamespace(CurrentExpandCollapseState=3 if leaf else 0)
    def children(self):
        if self.element_info.control_type=="TreeItem" and self.iface_expand_collapse.CurrentExpandCollapseState==0:
            return []
        return self._children
    def expand(self):
        self.iface_expand_collapse.CurrentExpandCollapseState=1
    def collapse(self):
        self.iface_expand_collapse.CurrentExpandCollapseState=0

def test_recursive_native_scan():
    leaf=Node("Set variable",ADAPTERS["Set variable"][1],leaf=True)
    extra=Node("Create new list","Variables.CreateNewList",leaf=True)
    nested=Node("Nested","Variables.Nested",children=[extra])
    cat=Node("Variables","Variables",children=[leaf,nested])
    group=Node("Actions","",kind="Group",children=[cat])
    cloud=Node("Cloud connectors","",kind="Group",children=[Node("Cloud","cloud")])
    tree=Node("Actions","ActionsTreeView",kind="Tree",children=[group,cloud])
    library=NativeLibrary(None)
    assert [x.element_info.automation_id for x in library._categories(tree)]==["Variables"]
    result=library._scan_category(tree,"Variables")
    assert result["complete_observed_tree"]
    assert result["observed_actions"]==2
    assert cat.iface_expand_collapse.CurrentExpandCollapseState==0
    assert nested.iface_expand_collapse.CurrentExpandCollapseState==0
    items=library.search("list")["entries"]
    assert len(items)==1 and items[0]["category_path"]==["Variables","Nested"]
    assert items[0]["semantic_adapter"]

def test_mcp_tools_registered():
    import server
    tools=asyncio.run(server.mcp.list_tools())
    names={x.name for x in tools}
    required={"pad_create_flow_from_spec","pad_run_flow","pad_get_execution_status","pad_read_test_outputs",
              "pad_list_native_categories","pad_scan_action_library","pad_scan_native_action_batch",
              "pad_search_native_actions","pad_batch_add_actions","pad_begin_discovered_action","pad_commit_discovered_action",
              "pad_cancel_discovered_action"}
    assert required<=names


def test_flow_name_does_not_grant_write_access():
    from pad_mcp.authoring import Authoring, TITLE
    from pad_mcp.models import PadError, Settings

    name = "Monthly review"
    plan = FlowSpec(name=name, actions=[ActionSpec(action="Wait", parameters={"seconds":"2"})])
    with pytest.raises(PadError) as err:
        Authoring(None, Settings()).create(plan.name, True, False)
    assert err.value.code == "WRITE_DISABLED"
    settings = Settings(ui_write_enabled=True, writable_title_prefixes=[TITLE + name])
    author = Authoring(None, settings)
    assert author.create(name, True, False)["dry_run"]
    with pytest.raises(PadError):
        author.create("Other review", True, False)

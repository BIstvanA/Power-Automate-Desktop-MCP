from types import SimpleNamespace
import asyncio
import pytest
from pad_mcp.authoring import Authoring, TITLE
from pad_mcp.discovered import DiscoveredAuthoring
from pad_mcp.models import PadError

class Item:
    def __init__(self,name="",aid="",kind="Text",children=()):
        self.element_info=SimpleNamespace(name=name,automation_id=aid,control_type=kind)
        self._children=list(children)
    def children(self):
        return self._children
    def descendants(self, control_type=None):
        items=[]
        for child in self._children:
            if control_type is None or child.element_info.control_type==control_type:
                items.append(child)
            items.extend(child.descendants(control_type))
        return items

def console():
    def row(name):
        return Item(name,kind="DataItem",children=[
            Item(name,"FlowNameTextBox"),Item("Not running","StatusButton","Button")])
    grid=Item("Flows","MyFlowsListGrid","DataGrid",[
        row("Example"),row("Production")])
    return SimpleNamespace(descendants=lambda control_type=None:
        [grid] if control_type=="DataGrid" else [])

def setup():
    root=console()
    meta={"hwnd":9,"pid":321,"process_created":111.25,"title":"Power Automate",
          "process_name":"PAD.Console.Host.exe"}
    windows=SimpleNamespace(list_windows=lambda:[meta],
                            window=lambda hwnd:(root,meta))
    author=Authoring(windows,SimpleNamespace(can_write=lambda *args:False))
    return author

class NavItem(Item):
    def __init__(self,name="",aid="",kind="Text",pid=321,visible=True,enabled=True):
        super().__init__(name=name,aid=aid,kind=kind)
        self.element_info.process_id=pid
        self._visible=visible
        self._enabled=enabled
        self.iface_selection_item=SimpleNamespace(Select=self._select)
        self.selected=False
    def is_visible(self):
        return self._visible
    def is_enabled(self):
        return self._enabled
    def _select(self):
        self.selected=True

def nav_setup(grid_visible=False,tab_visible=True,tab_enabled=True,tab_pid=321):
    tab=NavItem("Flows","FlowsTab","TabItem",tab_pid,tab_visible,tab_enabled)
    state={"grid_visible":grid_visible}
    def descendants(control_type=None):
        nodes=[tab]
        if state["grid_visible"]:
            nodes.append(Item("Flows","MyFlowsListGrid","DataGrid"))
        if control_type is None:
            return nodes
        return [node for node in nodes if node.element_info.control_type==control_type]
    def select():
        tab.selected=True
        state["grid_visible"]=True
    tab.iface_selection_item=SimpleNamespace(Select=select)
    root=SimpleNamespace(descendants=descendants)
    meta={"hwnd":9,"pid":321,"process_created":111.25,"title":"Power Automate",
          "process_name":"PAD.Console.Host.exe","exe":"PAD.Console.Host.exe"}
    windows=SimpleNamespace(list_windows=lambda:[meta],
                            window=lambda hwnd:(root,meta))
    author=Authoring(windows,SimpleNamespace(can_write=lambda *args:False))
    return author,root,meta,tab,state

def test_observed_console_rows_only():
    a=setup()
    d=a.list_console_flows("Example")
    assert d["visible_names"]==["Example"]
    assert d["complete_inventory"] is False
    assert a.reopen("Example",True,False)["dry_run"]
    assert a.reopen("Example",True,False)["matched_visible_rows"]==1

def test_reopen_invalid_and_missing():
    a=setup()
    with pytest.raises(PadError) as err:
        a.reopen(" ",True,True)
    assert err.value.code=="INVALID_FLOW_NAME"
    with pytest.raises(PadError) as err:
        a.reopen("Missing",True,True)
    assert err.value.code=="FLOW_NOT_UNIQUELY_VISIBLE"

def test_reopen_requires_confirmation_before_click():
    a=setup()
    with pytest.raises(PadError) as err:
        a.reopen("Example",False,False)
    assert err.value.code=="CONFIRM_REQUIRED"

def test_show_my_flows_requires_confirmation():
    a,root,meta,tab,state=nav_setup()
    with pytest.raises(PadError) as err:
        a.show_my_flows(False)
    assert err.value.code=="CONFIRM_REQUIRED"
    assert tab.selected is False

def test_show_my_flows_successfully_selects_and_verifies_grid():
    a,root,meta,tab,state=nav_setup()
    result=a.show_my_flows(True)
    assert tab.selected is True
    assert state["grid_visible"] is True
    assert result=={"console_hwnd":9,"grid_visible":True}

def test_show_my_flows_verifies_grid_visibility(monkeypatch):
    from pad_mcp import authoring as module
    a,root,meta,tab,state=nav_setup()
    tab.iface_selection_item=SimpleNamespace(Select=lambda: None)
    monkeypatch.setattr(module,"wait_for",lambda fn,timeout=7:
                        (_ for _ in ()).throw(PadError("POSTCONDITION_TIMEOUT","Grid not visible.")))
    with pytest.raises(PadError) as err:
        a.show_my_flows(True)
    assert err.value.code=="POSTCONDITION_TIMEOUT"

def test_show_my_flows_is_idempotent():
    a,root,meta,tab,state=nav_setup(grid_visible=True)
    result=a.show_my_flows(True)
    assert tab.selected is False
    assert result=={"console_hwnd":9,"grid_visible":True}

def test_show_my_flows_rejects_console_process_replacement():
    a,root,initial,tab,state=nav_setup()
    replacement=dict(initial,pid=322,process_created=222.25)
    def select():
        tab.selected=True
        a.windows.list_windows=lambda:[replacement]
        a.windows.window=lambda hwnd:(root,replacement)
    tab.iface_selection_item=SimpleNamespace(Select=select)
    with pytest.raises(PadError) as err:
        a.show_my_flows(True)
    assert err.value.code=="CONSOLE_CHANGED"

def test_dialog_inspection_without_pending(monkeypatch):
    from pad_mcp import discovered as module
    dialog=Item("Wait","DialogWindow","Window")
    dialog.handle=108
    root=object()
    author=SimpleNamespace(_designer=lambda hwnd:(root,{"process_created":1},"Example"),
                           _policy=lambda name:None)
    x=DiscoveredAuthoring(author,None)
    monkeypatch.setattr(module,"candidates",lambda parent,kind=None,aid=None,name=None:[dialog]
                        if kind=="Window" else [])
    assert x.inspect_dialog(5)["dialog_open"]
    assert x.inspect_dialog(5)["pending_record"] is False

def test_recover_dialog_dry_run_and_reject_mismatch(monkeypatch):
    from pad_mcp import discovered as module
    dialog=Item("Wait","DialogWindow","Window")
    dialog.handle=108
    root=object()
    author=SimpleNamespace(_designer=lambda hwnd,*args:(root,{"process_created":1},"Example"),
                           _policy=lambda name:None,
                           _snapshot=lambda root,meta:{"complete_single_subflow":True,"error_count":0,"action_count":2,
                                                       "subflow_count":1})
    x=DiscoveredAuthoring(author,None)
    monkeypatch.setattr(module,"candidates",lambda parent,kind=None,aid=None,name=None:[dialog]
                        if kind=="Window" else [])
    with pytest.raises(PadError) as err:
        x.recover_dialog(5,"Other",True,False)
    assert err.value.code=="DIALOG_NOT_MATCHED"
    assert x.recover_dialog(5,"Wait",True,False)["before_count"]==2
    assert not x.pending

def test_registered_recovery_tools():
    import server
    tools=asyncio.run(server.mcp.list_tools())
    assert {"pad_list_console_flows","pad_reopen_flow",
            "pad_show_my_flows","pad_inspect_action_dialog","pad_recover_action_dialog",
            "pad_get_recovery_state"} <= {x.name for x in tools}


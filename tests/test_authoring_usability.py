from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from pad_mcp.authoring import ActionSpec, FlowSpec
from pad_mcp.discovered import DiscoveredAuthoring, FieldBinding
from pad_mcp.kb_guard import KBGuard
from pad_mcp.knowledge import KnowledgeBase
from pad_mcp.library import NativeLibrary
from pad_mcp.models import Effect, PadError, Selector, Settings, UIChange
from pad_mcp.native_text import assign_value, validate_native_text
from pad_mcp.windows import Windows


VALID_TEXTS = [
    r"C:\Temp",
    r"C:\Users\Example\Documents",
    r"C:\Program Files (x86)\Application",
    r"\\server\share\folder",
    r"C:\Árvíz\Documente",
    "*.xlsx",
    "*.csv",
    "*.xlsx;*.xls",
    "%Folder%",
    "%CurrentItem%",
    "%Files[0]%",
    r"%Folder%\*.xlsx",
    "https://example.com?a=1&b=2",
    "{ENTER}",
    "%CurrentItem.Name% + 1",
    "first line\nsecond\tline",
    '{"name":"Árvíz","items":[1,2]}',
    "SELECT * FROM Files WHERE path LIKE '%Folder%'",
    "<p title=\"x\">A&B</p>",
]


@pytest.mark.parametrize("value", VALID_TEXTS)
def test_native_text_accepts_literal_unicode_and_pad_expressions(value):
    assert validate_native_text(value) == value
    assert FieldBinding(automation_id="EditableTextBox", name="Value",
                        operation="text", value=value).value == value


def test_native_text_rejects_oversize_controls_and_unpaired_surrogates():
    with pytest.raises(ValueError):
        validate_native_text("x" * 16385)
    for value in ("\0", "\x01", "\x7f", "\ud800"):
        with pytest.raises(ValueError):
            validate_native_text(value)
    with pytest.raises(ValidationError):
        FieldBinding(automation_id="EditableTextBox", name="x",
                     operation="text", value="x" * 16385)


class ValuePattern:
    def __init__(self, value="", readonly=False):
        self.CurrentValue = value
        self.CurrentIsReadOnly = readonly

    def SetValue(self, value):
        self.CurrentValue = value.replace("\n", "\r\n")


class ValueControl:
    def __init__(self, value="", readonly=False, password=False):
        self.iface_value = ValuePattern(value, readonly)
        self.element_info = SimpleNamespace(
            element=SimpleNamespace(CurrentIsPassword=password))


def test_value_pattern_assignment_and_normalized_readback():
    control = ValueControl("before")
    assign_value(control, "one\ntwo")
    assert control.iface_value.CurrentValue == "one\r\ntwo"


@pytest.mark.parametrize("control,code", [
    (ValueControl(readonly=True), "FIELD_READ_ONLY"),
    (ValueControl(password=True), "PROTECTED"),
])
def test_value_pattern_rejects_password_and_read_only_fields(control, code):
    with pytest.raises(PadError) as err:
        assign_value(control, "ordinary text")
    assert err.value.code == code


def draft_author():
    author = SimpleNamespace(guard=KBGuard(KnowledgeBase()))
    return DiscoveredAuthoring(author, NativeLibrary(None))


def test_get_files_bindings_match_real_kb_record_and_output_control():
    editor = draft_author()
    entry = {"name": "Get files in folder", "action_id": "Folder.GetFiles"}
    bindings = [
        FieldBinding(automation_id="EditableTextBox", name="Folder",
                     operation="text", value=r"C:\Temp"),
        FieldBinding(automation_id="EditableTextBox", name="File filter",
                     operation="text", value="*.xlsx"),
        FieldBinding(automation_id="ActionDialogVariableEditableTextBox", name="",
                     operation="text", value="Files"),
        FieldBinding(automation_id="BooleanArgumentTemplateToggleButton",
                     name="Include subfolders:", operation="toggle", value="on"),
    ]
    result = editor._draft_bindings_check(entry, bindings)
    assert result["draft_only"] and not result["execution_eligible"]
    assert result["documented_binding_count"] == 4
    with pytest.raises(PadError, match="variable identifier"):
        editor._draft_bindings_check(entry, [FieldBinding(
            automation_id="ActionDialogVariableEditableTextBox", name="",
            operation="text", value="%Files%")])


@pytest.mark.parametrize("action,parameters", [
    ("Wait", {"seconds": "120"}),
    ("Wait", {"seconds": "%Delay%"}),
    ("Generate random number", {"minimum": "-500", "maximum": "999999999"}),
])
def test_native_draft_numeric_bindings_are_delegated_to_pad(action, parameters):
    editor = draft_author()
    from pad_mcp.semantic import catalog, resolve
    from pad_mcp.authoring import ADAPTERS
    item = resolve(catalog(editor.author.guard.kb), ADAPTERS[action][1])
    entry = {"name": action, "action_id": item["pad_automation_id"]}
    bindings = [
        FieldBinding(automation_id=field_id, name=field_name, operation="text", value=value)
        for value, (field_id, field_name) in zip(parameters.values(), ADAPTERS[action][2].values())
    ]
    result = editor._draft_bindings_check(entry, bindings)
    assert result["draft_only"] and not result["execution_eligible"]


def test_native_action_cache_miss_resolves_all_exact_kb_identifiers_without_ui():
    editor=draft_author()
    editor.author._designer=lambda *args:(_ for _ in ()).throw(AssertionError("UI touched"))
    for target in ("pad.action.dd90cf251976a5ad025b",
                   "Folder.GetFiles","Get files in folder"):
        result=editor.begin(17,"Folder",target,True,False)
        assert result["scan_required"]
        assert result["resolved_action_id"]=="Folder.GetFiles"


def test_cached_native_action_is_reused_without_requesting_scan():
    editor=draft_author()
    meta={"hwnd":17,"pid":42,"process_created":123.5,
          "exe":"PAD.Designer.exe","pad_version":"test",
          "title":"Power Automate | Demo"}
    root=object()
    state={"hwnd":17,"title":meta["title"],"actions":[],"action_count":0,
           "complete_single_subflow":True,"error_count":0}
    editor.author._designer=lambda hwnd,*args:(root,meta,"Demo")
    editor.author._snapshot=lambda root,meta:state
    editor.library.source=(17,123.5,"PAD.Designer.exe","test")
    editor.library.entries[( "Folder",(), "Folder.GetFiles")]={
        "category_id":"Folder","action_id":"Folder.GetFiles",
        "name":"Get files in folder","category_path":["Folder"]}
    result=editor.begin(17,"Folder","Get files in folder",True,False)
    assert result["scan_required"] is False
    assert result["entry"]["name"]=="Get files in folder"


def test_native_category_listing_is_passive_and_does_not_focus_or_clear_search():
    category=SimpleNamespace(element_info=SimpleNamespace(
        control_type="TreeItem",automation_id="Folder",name="Folder"))
    group=SimpleNamespace(element_info=SimpleNamespace(
        control_type="Group",automation_id="",name="Actions"),
        children=lambda:[category])
    tree=SimpleNamespace(element_info=SimpleNamespace(
        control_type="Tree",automation_id="ActionsTreeView",name="Actions"),
        children=lambda:[group])
    root=SimpleNamespace(descendants=lambda control_type=None:
                         [tree] if control_type in (None,"Tree") else [])
    actions=[]
    author=SimpleNamespace(
        _designer=lambda hwnd:(root,{"hwnd":hwnd,"process_created":1,
                                    "exe":"PAD.exe","pad_version":"1"},"Demo"),
        _dialog=lambda root:None,
        _focus=lambda root:actions.append("focus"))
    library=NativeLibrary(author)
    assert library.list_categories(8,False)==[{"category_id":"Folder","name":"Folder"}]
    assert actions==[]


def test_library_scan_requires_explicit_confirmation_without_write_policy():
    editor=draft_author()
    tree=SimpleNamespace(element_info=SimpleNamespace(
        control_type="Tree",automation_id="ActionsTreeView",name="Actions"))
    root=SimpleNamespace(descendants=lambda control_type=None:
                         [tree] if control_type in (None,"Tree") else [])
    editor.author._designer=lambda hwnd:(root,{"hwnd":hwnd,"process_created":1,
                                               "exe":"PAD.exe","pad_version":"1"},"Demo")
    editor.author._policy=lambda name:(_ for _ in ()).throw(AssertionError("write policy checked"))
    with pytest.raises(PadError) as err:
        editor.library.scan_category(8,"Folder",False)
    assert err.value.code=="CONFIRM_REQUIRED"


def test_designer_identity_change_during_on_demand_scan_aborts_insertion():
    editor=draft_author()
    root=object()
    first={"hwnd":17,"pid":42,"process_created":123.5,"exe":"PAD.exe",
           "pad_version":"test","title":"Power Automate | Demo"}
    changed=dict(first,pid=43,process_created=999.0)
    calls=[]
    def designer(hwnd,*args):
        calls.append(True)
        return root,(first if len(calls)==1 else changed),"Demo"
    editor.author._designer=designer
    state={"hwnd":17,"title":first["title"],"actions":[],"action_count":0,
           "complete_single_subflow":True,"error_count":0}
    editor.author._snapshot=lambda root,meta:state
    editor.library.scan_category=lambda *args,**kwargs:{"complete_observed_tree":True}
    with pytest.raises(PadError) as err:
        editor.begin(17,"Folder","Get files in folder",False,True)
    assert err.value.code=="DESIGNER_CHANGED"


def test_display_message_dynamic_timeout_requires_enabled_toggle():
    editor = draft_author()
    entry = {"name": "Display message", "action_id": "Display.ShowMessageDialog"}
    auto = FieldBinding(automation_id="BooleanArgumentTemplateToggleButton",
                        name="Close message box automatically:", operation="toggle", value="on")
    timeout = FieldBinding(automation_id="EditableTextBox", name="Timeout",
                           operation="text", value="%Delay%")
    assert editor._draft_bindings_check(entry, [auto, timeout])["draft_only"]
    with pytest.raises(PadError):
        editor._draft_bindings_check(entry, [timeout, auto])


def test_flow_spec_supports_200_actions_and_structured_text_limit():
    action = ActionSpec(action="Wait", parameters={"seconds": "2"})
    assert len(FlowSpec(name="Large plan", actions=[action] * 200).actions) == 200
    with pytest.raises(ValidationError):
        FlowSpec(name="Too many", actions=[action] * 201)
    with pytest.raises(ValueError):
        ActionSpec(action="Set variable", parameters={"variable": "V", "value": "x" * 16385})


def test_save_label_edit_allowed_but_save_button_invocation_blocked():
    settings = Settings(ui_write_enabled=True,
                        writable_title_prefixes=["Power Automate | Demo"])
    windows = Windows(settings)
    windows.connected = {"hwnd": 9}
    meta = {"hwnd": 9, "title": "Power Automate | Demo",
            "process_name": "PAD.Designer.exe"}
    edit = {"name": "Save folder", "automation_id": "SaveFolderEdit",
            "control_type": "Edit", "enabled": True, "visible": True,
            "protected": False}
    change = UIChange(target=dict(hwnd=9,pid=1,process_created=1.0,path=[],
                                  runtime_id=[1],name="Save folder",
                                  automation_id="SaveFolderEdit",control_type="Edit"),
                      operation="set_text",text=r"C:\Temp",
                      dry_run=False,confirm=True)
    windows.authorize(meta, edit, change)
    button = dict(edit, name="Save", automation_id="SaveButton", control_type="Button")
    invoke = UIChange(target=dict(hwnd=9,pid=1,process_created=1.0,path=[],
                                  runtime_id=[2],name="Save",
                                  automation_id="SaveButton",control_type="Button"),
                      operation="invoke",expected=Effect(selector=Selector(name="Saved")),
                      dry_run=False,confirm=True)
    with pytest.raises(PadError, match="manual only"):
        windows.authorize(meta, button, invoke)


def test_generic_set_text_noop_and_rejection_preserve_evidence(monkeypatch):
    settings = Settings(ui_write_enabled=True,
                        writable_title_prefixes=["Power Automate | Demo"])
    windows = Windows(settings)
    windows.connected = {"hwnd": 9}
    meta = {"hwnd": 9, "title": "Power Automate | Demo",
            "process_name": "PAD.Designer.exe"}
    value = ValueControl("C:\\Temp")
    value.is_visible = lambda: True
    value.is_enabled = lambda: True
    node = {"name":"Folder","automation_id":"FolderEdit","control_type":"Edit",
            "enabled":True,"visible":True,"protected":False}
    ref = dict(hwnd=9,pid=1,process_created=1.0,path=[],runtime_id=[1],
               name="Folder",automation_id="FolderEdit",control_type="Edit")
    change = UIChange(target=ref,operation="set_text",text=r"C:\Temp",
                      dry_run=False,confirm=True)
    monkeypatch.setattr(windows,"resolve",lambda ref:(value,meta,node))
    monkeypatch.setattr(windows,"foreground",lambda hwnd:None)
    calls=[]
    result=windows.apply(change,lambda:calls.append("invalidate"))
    assert result["performed"] is False and result["verified_ui_effect"]
    assert calls == []

    value.iface_value.CurrentIsReadOnly=True
    with pytest.raises(PadError) as err:
        windows.apply(change,lambda:calls.append("invalidate"))
    assert err.value.code == "FIELD_READ_ONLY"
    assert calls == []


def test_generic_set_text_assigns_valuepattern_after_preflight(monkeypatch):
    settings = Settings(ui_write_enabled=True,
                        writable_title_prefixes=["Power Automate | Demo"])
    windows = Windows(settings)
    windows.connected = {"hwnd": 9}
    meta = {"hwnd": 9, "title": "Power Automate | Demo",
            "process_name": "PAD.Designer.exe"}
    value = ValueControl("old")
    value.is_visible = lambda: True
    value.is_enabled = lambda: True
    node = {"name":"Save folder","automation_id":"SaveFolderEdit","control_type":"Edit",
            "enabled":True,"visible":True,"protected":False}
    ref = dict(hwnd=9,pid=1,process_created=1.0,path=[],runtime_id=[1],
               name="Save folder",automation_id="SaveFolderEdit",control_type="Edit")
    change=UIChange(target=ref,operation="set_text",text="new",
                    dry_run=False,confirm=True)
    monkeypatch.setattr(windows,"resolve",lambda ref:(value,meta,node))
    monkeypatch.setattr(windows,"foreground",lambda hwnd:None)
    monkeypatch.setattr(windows,"_not_obscured",lambda control,hwnd:None)
    calls=[]
    result=windows.apply(change,lambda:calls.append("invalidate"))
    assert value.iface_value.CurrentValue == "new"
    assert result["performed"] and result["verified_ui_effect"]
    assert calls == ["invalidate"]


def test_dry_run_native_discovery_cache_miss_does_not_inspect_designer():
    editor = draft_author()
    editor.author._designer = lambda *args: (_ for _ in ()).throw(AssertionError("UI touched"))
    result = editor.begin(17,"Folder","Get files in folder",True,False)
    assert result["scan_required"]
    assert result["resolved_action_id"] == "Folder.GetFiles"
    assert result["requested_category_id"] == "Folder"


def test_native_library_requires_confirmation_before_navigation():
    tree = SimpleNamespace(element_info=SimpleNamespace(
        control_type="Tree",automation_id="ActionsTreeView",name="Actions"))
    root = SimpleNamespace(descendants=lambda control_type=None:
                           [tree] if control_type in (None,"Tree") else [])
    author = SimpleNamespace(
        _designer=lambda hwnd:(root,{"hwnd":hwnd,"process_created":1,"exe":"PAD.exe",
                                     "pad_version":"1"},"Demo"),
        _dialog=lambda root:None,
        _focus=lambda root:(_ for _ in ()).throw(AssertionError("unexpected focus")))
    library=NativeLibrary(author)
    with pytest.raises(PadError) as err:
        library._tree(3,False,navigate=True)
    assert err.value.code=="CONFIRM_REQUIRED"

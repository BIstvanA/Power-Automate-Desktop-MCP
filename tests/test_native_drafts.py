from types import SimpleNamespace

import pytest

from pad_mcp.authoring import ActionSpec, Authoring, FlowSpec, TITLE
from pad_mcp.checkpoints import snapshot_digest
from pad_mcp.discovered import DiscoveredAuthoring
from pad_mcp.library import NativeLibrary
from pad_mcp.models import PadError, Settings


META = {"hwnd": 77, "pid": 42, "process_created": 123.5,
        "title": TITLE + "Draft test", "pad_version": "test"}


def state(actions):
    return {"hwnd": META["hwnd"], "title": META["title"], "actions": actions,
            "action_count": len(actions), "complete_single_subflow": True,
            "error_count": 0}


def native_author():
    return Authoring(SimpleNamespace(), Settings())


def test_native_draft_fingerprint_binds_identity_and_full_action_sequence():
    author=native_author()
    rows=[{"index":1,"action":"Get files in folder",
           "native_label":"Get files in folder","visible_details":["Get files in folder"]}]
    current=state(rows)
    author.remember_native_draft(META,current)
    marker=author.native_drafts[META["hwnd"]]
    assert marker["hwnd"]==META["hwnd"]
    assert marker["process_created"]==META["process_created"]
    assert marker["title"]==META["title"]
    assert marker["digest"]==snapshot_digest(rows)
    assert author.is_native_draft(META["hwnd"],META,current)
    assert not author.is_native_draft(META["hwnd"],dict(META,process_created=999),current)
    changed=state([dict(rows[0],visible_details=["Get files in folder","changed"])])
    assert not author.is_native_draft(META["hwnd"],META,changed)


def test_native_draft_requires_complete_inventory_and_zero_errors():
    author=native_author()
    bad=state([{"action":"Get files in folder"}])
    bad["error_count"]=1
    with pytest.raises(PadError):
        author.remember_native_draft(META,bad)
    bad["error_count"]=0
    bad["complete_single_subflow"]=False
    with pytest.raises(PadError):
        author.remember_native_draft(META,bad)


def test_native_draft_save_preview_is_available_but_not_semantic():
    author=native_author()
    rows=[{"index":1,"action":"Get files in folder",
           "native_label":"Get files in folder","visible_details":["Get files in folder"]}]
    current=state(rows)
    author.remember_native_draft(META,current)
    author._designer=lambda hwnd,*args:(object(),META,"Draft test")
    author._policy=lambda name:None
    author.validate=lambda hwnd:dict(current,passes_visible_checks=True)
    author.semantic_check=lambda *args:(_ for _ in ()).throw(
        PadError("KB_VERIFICATION_REQUIRED","not semantic"))
    result=author.save(META["hwnd"],True,False)
    assert result["native_draft_save_available"]
    assert not result["passes_semantic_checks"]
    assert result["semantic"]["draft_only"]
    assert not result["semantic"]["execution_eligible"]


def test_native_draft_save_checks_button_and_status_without_checkpoint():
    author=native_author()
    rows=[{"index":1,"action":"Get files in folder",
           "native_label":"Get files in folder","visible_details":["Get files in folder"]}]
    current=state(rows)
    current.update(passes_visible_checks=True,designer_status="Status: Ready")
    author.remember_native_draft(META,current)

    class Button:
        element_info=SimpleNamespace(name="Save draft",automation_id="",control_type="Button")
        def is_enabled(self): return True
        def invoke(self): current["designer_status"]="Status: Saved draft"

    button=Button()
    container=SimpleNamespace(
        element_info=SimpleNamespace(name="",automation_id="SaveDraftFlowButton",control_type="Custom"),
        descendants=lambda control_type=None:[button] if control_type in (None,"Button") else [])
    root=SimpleNamespace(descendants=lambda control_type=None:
                         [container,button] if control_type in (None,"Custom","Button") else [])
    author._designer=lambda hwnd,*args:(root,META,"Draft test")
    author._policy=lambda name:None
    author.validate=lambda hwnd:dict(current,passes_visible_checks=True)
    author.semantic_check=lambda *args:(_ for _ in ()).throw(
        PadError("KB_VERIFICATION_REQUIRED","not semantic"))
    author._dialog=lambda root:None
    author._focus=lambda root:None
    author._click=lambda root, target:target.invoke()
    author._snapshot=lambda root,meta:dict(current)
    author.checkpoints=SimpleNamespace(revoke=lambda name:None,
                                       record=lambda *args:pytest.fail("native draft must not checkpoint"))
    result=author.save(META["hwnd"],False,True)
    assert result["draft_only"] and not result["execution_eligible"]
    assert result["draft_status_verified"] and not result["persistence_verified"]
    assert result["execution_checkpoint"]["stored"] is False


def test_native_draft_cannot_be_run():
    author=native_author()
    rows=[{"index":1,"action":"Get files in folder",
           "native_label":"Get files in folder","visible_details":["Get files in folder"]}]
    current=state(rows)
    author.remember_native_draft(META,current)
    author._designer=lambda hwnd,*args:(object(),META,"Draft test")
    author._policy=lambda name:None
    author.validate=lambda hwnd:dict(current,passes_visible_checks=True)
    with pytest.raises(PadError) as err:
        author.execution(META["hwnd"],"run",True,False)
    assert err.value.code=="NATIVE_DRAFT_ONLY"


def test_native_action_result_requires_exactly_one_expected_append():
    class Fake:
        def __init__(self,live):
            self.live=live
            self.recorded=[]
            self.checkpoints=SimpleNamespace(revoke=lambda name:None)
            self.created={}
            self.drafts={}
            self.restored={}
        def _designer(self,hwnd):
            return object(),META,"Draft test"
        def _snapshot(self,root,meta):
            return self.live
        def remember_native_draft(self,meta,flow,*,already_observed=False):
            assert already_observed
            self.recorded.append(flow)

    old=[{"action":"Wait","native_label":"Wait"}]
    expected={"name":"Get files in folder"}
    after=state(old+[{"action":"Get files in folder","native_label":"Get files in folder"}])
    fake=Fake(after)
    result=DiscoveredAuthoring(fake,NativeLibrary(None))._result(expected,state(old),after,META)
    assert result["verified_ui_sequence"]
    assert len(fake.recorded)==1

    multiple=state(old+[
        {"action":"Get files in folder","native_label":"Get files in folder"},
        {"action":"Wait","native_label":"Wait"}])
    fake=Fake(multiple)
    result=DiscoveredAuthoring(fake,NativeLibrary(None))._result(expected,state(old),multiple,META)
    assert not result["verified_ui_sequence"]
    assert not fake.recorded


def test_structured_action_can_append_after_native_draft_without_semantic_proof():
    author=native_author()
    spec=ActionSpec(action="Display message",parameters={
        "title":"Files","message":"%Files[0]%"})
    result=author._check_native_draft_action(spec)
    assert result["draft_only"] and not result["execution_eligible"]


def test_resumable_plan_accepts_exact_current_session_prefix_and_remaining_steps():
    author=native_author()
    first=ActionSpec(action="Wait",parameters={"seconds":"2"})
    second=ActionSpec(action="Display message",parameters={
        "title":"Done","message":"Ready","auto_close_seconds":"3"})
    plan=FlowSpec(name="Draft test",actions=[first,second])
    rows=[{"index":1,"action":"Wait","visible_details":["Wait","2"]}]
    author.created[META["hwnd"]]=(META["process_created"],rows,[first.model_dump()])
    result=author.check_plan_prefix(META["hwnd"],plan,META,state(rows))
    assert result["verified_prefix_count"]==1
    assert result["remaining_actions"]==[second.model_dump()]


def test_resumable_plan_rejects_parameter_change_and_native_draft_evidence():
    author=native_author()
    existing=ActionSpec(action="Wait",parameters={"seconds":"2"})
    plan=FlowSpec(name="Draft test",actions=[
        ActionSpec(action="Wait",parameters={"seconds":"3"})])
    rows=[{"index":1,"action":"Wait","visible_details":["Wait","2"]}]
    author.created[META["hwnd"]]=(META["process_created"],rows,[existing.model_dump()])
    with pytest.raises(PadError,match="parameters"):
        author.check_plan_prefix(META["hwnd"],plan,META,state(rows))
    author.native_drafts[META["hwnd"]]={}
    with pytest.raises(PadError,match="native draft"):
        author.check_plan_prefix(META["hwnd"],plan,META,state(rows))


def test_large_structured_plan_is_bounded_at_200():
    item=ActionSpec(action="Wait",parameters={"seconds":"2"})
    assert len(FlowSpec(name="Draft test",actions=[item]*200).actions)==200
    with pytest.raises(Exception):
        FlowSpec(name="Draft test",actions=[item]*201)

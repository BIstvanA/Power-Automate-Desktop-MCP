"""Protected checkpoint and post-restart semantic eligibility safety."""
import asyncio
import json
from types import SimpleNamespace
import pytest
from pad_mcp.authoring import Authoring, TESTED_VERSION, TITLE
from pad_mcp.checkpoints import Checkpoints
from pad_mcp.models import PadError

FLOW="Checkpoint Test"
ACTIONS=[
    {"index":1,"action":"Wait","native_label":"Wait","visible_details":["Wait","2"]},
    {"index":2,"action":"Display message","native_label":"Display message",
     "visible_details":["Display message","Close message box automatically: True"]},
]
SPECS=[
    {"action":"Wait","parameters":{"seconds":"2"}},
    {"action":"Display message","parameters":{"title":"Hi","message":"Done","auto_close_seconds":"2"}},
]

def store(tmp_path):
    return Checkpoints(directory=tmp_path, seal=lambda b:b"sealed:"+b,
                       unseal=lambda b:b[len(b"sealed:"):] if b.startswith(b"sealed:") else (_ for _ in ()).throw(ValueError()))

def test_checkpoint_lifecycle(tmp_path):
    c=store(tmp_path)
    c.record(FLOW,TESTED_VERSION,ACTIONS,SPECS)
    assert c.inspect(FLOW,TESTED_VERSION,ACTIONS)["matches"]
    assert c.inspect(FLOW,"DIFFERENT",ACTIONS)["mismatches"]==["PAD_VERSION_CHANGED"]
    changed=[dict(x) for x in ACTIONS]
    changed[1]["visible_details"]=["Display message","other"]
    assert "VISIBLE_DETAILS_CHANGED" in c.inspect(FLOW,TESTED_VERSION,changed)["mismatches"]
    c.revoke(FLOW)
    with pytest.raises(PadError) as err:
        c.read(FLOW)
    assert err.value.code=="NO_CHECKPOINT"

def test_no_raw_parameters_in_checkpoint(tmp_path):
    c=store(tmp_path)
    c.record(FLOW,TESTED_VERSION,ACTIONS,SPECS)
    blob=next(tmp_path.iterdir()).read_bytes()
    assert b"Hi" not in blob
    assert b"Done" not in blob
    assert b"seconds" not in blob
    assert b"visible_details" not in blob

def test_blocking_message_cannot_be_checkpointed(tmp_path):
    c=store(tmp_path)
    bad=[dict(x) for x in SPECS]
    bad[1]={"action":"Display message","parameters":{"title":"Hi","message":"Done"}}
    with pytest.raises(PadError) as err:
        c.record(FLOW,TESTED_VERSION,ACTIONS,bad)
    assert err.value.code=="CHECKPOINT_BLOCKING"

def fake_author(tmp_path):
    author=Authoring(SimpleNamespace(),SimpleNamespace(
        can_write=lambda *args:True,semantic_execution_enabled=True))
    author.checkpoints=store(tmp_path)
    from pad_mcp.semantic import validate
    proof = validate(author.guard.kb, SPECS, ACTIONS)
    author.checkpoints.record(FLOW,TESTED_VERSION,ACTIONS,SPECS,proof)
    root=object()
    meta={"hwnd":77,"title":TITLE+FLOW,
          "process_name":"PAD.Designer.exe",
          "process_created":111.1,"pad_version":TESTED_VERSION}
    state={"hwnd":77,"title":TITLE+FLOW,
           "complete_single_subflow":True,"error_count":0,
           "designer_status":"Status: Saved draft",
           "actions":ACTIONS,"action_count":2}
    author._designer=lambda hwnd,*args:(root,meta,FLOW)
    author._snapshot=lambda root,meta:state
    author._dialog=lambda root:None
    author._focus=lambda root:None
    return author,state

def test_restore_needs_explicit_confirmation(tmp_path):
    a,state=fake_author(tmp_path)
    x=a.restore_execution(77,True,False)
    assert x["eligible"] and x["dry_run"] and not x["restored"]
    assert not a.restored
    with pytest.raises(PadError) as err:
        a.restore_execution(77,False,False)
    assert err.value.code=="CONFIRM_REQUIRED"
    assert not a.restored

def test_confirmed_restoration_rehydrates_semantic_provenance(tmp_path):
    a,state=fake_author(tmp_path)
    x=a.restore_execution(77,False,True)
    assert x["restored"] and not x["executed"]
    assert a.created[77][2][0]["action"]=="Wait"
    assert a.created[77][2][1]["parameters"]["auto_close_seconds"]=="checkpoint_verified"

def test_modified_flow_never_restores(tmp_path):
    a,state=fake_author(tmp_path)
    state["actions"]=ACTIONS[:1]
    result=a.restore_execution(77,False,True)
    assert not result["eligible"]
    assert "ACTION_COUNT_CHANGED" in result["check"]["mismatches"]
    assert not a.restored

def test_mismatched_version_never_restores(tmp_path):
    a,state=fake_author(tmp_path)
    orig=a._designer
    a._designer=lambda hwnd,*args:(orig(hwnd)[0],
                                     dict(orig(hwnd)[1],pad_version="other"),FLOW)
    x=a.restore_execution(77,False,True)
    assert not x["eligible"]
    assert x["check"]["mismatches"]==["PAD_VERSION_CHANGED"]

def test_registered_restore_tool():
    import server
    names={x.name for x in asyncio.run(server.mcp.list_tools())}
    assert "pad_restore_execution_eligibility" in names

from pathlib import Path
from types import SimpleNamespace
import pytest
from pad_mcp.knowledge import KnowledgeBase
from pad_mcp.semantic import validate, existing, bindings_check, AUTO, PadError
from pad_mcp.authoring import Authoring, ActionSpec
from pad_mcp.kb_guard import KBGuard

KB = KnowledgeBase()
SET = dict(action="Set variable", parameters=dict(variable="Probe", value="ORCA"))
MSG = dict(action="Display message", parameters=dict(title="Test", message="%probe%", auto_close_seconds="3"))
WAIT = dict(action="Wait", parameters=dict(seconds="1"))
DATE = dict(action="Get current date and time", parameters={})
RAND = dict(action="Generate random number", parameters=dict(minimum="1", maximum="2"))


def test_plan():
    report = validate(KB, [DATE, RAND, SET, MSG, WAIT] * 2)
    assert len(report["kb_evidence"]) == 10
    assert "ORCA" not in str(report)
    assert report["kb_evidence"][3]["references"] == 1


@pytest.mark.parametrize("plan", [
    [MSG, SET], [dict(action="Wait", parameters={"seconds":"61"})],
    [dict(action="Generate random number", parameters=dict(minimum="2", maximum="1"))],
    [dict(action="Set variable", parameters=dict(variable="X", value="%X%"))],
    [dict(action="Set variable", parameters=dict(variable="X", value="%a + b%"))],
    [dict(action="Display message", parameters=dict(title=" ", message="hello"))],
    [dict(action="Display message", parameters=dict(title="test", message="ok", auto_close_seconds="0"))],
])
def test_bad_plan(plan):
    with pytest.raises(PadError):
        validate(KB, plan)


def test_missing_documented_field(monkeypatch):
    kb = KnowledgeBase(KB.root)
    data = kb._load("action_details")
    next(x for x in data["actions"] if x["display_name"] == "Wait")["initially_visible_fields"] = []
    monkeypatch.setattr(kb, "_load", lambda k: data if k == "action_details" else KB._load(k))
    with pytest.raises(PadError):
        validate(kb, [WAIT])


def test_conditional():
    entry = dict(name="Display message")
    switch = SimpleNamespace(automation_id=AUTO[0], name=AUTO[1], operation="toggle", value="on")
    timeout = SimpleNamespace(automation_id="EditableTextBox", name="Timeout", operation="text", value="3")
    assert bindings_check(KB, entry, [switch, timeout])
    for seq in ([timeout], [switch], [timeout, switch]):
        with pytest.raises(PadError):
            bindings_check(KB, entry, seq)


def test_existing():
    rows = [{"action":"Set variable"}, {"action":"Display message"}]
    state = dict(actions=rows, action_count=2, complete_single_subflow=True)
    author = SimpleNamespace(guard=KBGuard(KB), created={1:(7, rows, [SET, MSG])})
    args = author, 1, dict(process_created=7, pad_version="v"), "test", state
    proof = existing(*args)
    assert proof["source"] == "session"
    author.created.clear()
    check = dict(matches=True, semantic_proof=proof)
    author.checkpoints = SimpleNamespace(inspect=lambda *a: check)
    assert existing(*args)["source"] == "checkpoint"
    check["matches"] = False
    with pytest.raises(PadError):
        existing(*args)
    check.update(matches=True, semantic_proof=None)
    with pytest.raises(PadError):
        existing(*args)
    state["complete_single_subflow"] = False
    with pytest.raises(PadError):
        existing(*args)


@pytest.mark.parametrize("operation", ["save", "run"])
def test_block_before_ui(operation):
    author = object.__new__(Authoring)
    author.guard = KBGuard(KB)
    author.created = {}
    author._designer = lambda hwnd: (None, {}, "test")
    author._policy = lambda name: None
    author.validate = lambda hwnd: dict(actions=[{"action":"Unverified XYZ"}], action_count=1,
                                        complete_single_subflow=True, passes_visible_checks=True)
    with pytest.raises(PadError, match="documented action"):
        if operation == "save":
            author.save(1, False, True)
        else:
            author.execution(1, "run", False, True)

@pytest.mark.parametrize("override", [dict(data_type="text"), dict(minimum=5), dict(maximum=0)])
def test_documented_numeric_constraints(monkeypatch, override):
    kb = KnowledgeBase(KB.root)
    data = kb._load("action_details")
    wait = next(x for x in data["actions"] if x["display_name"] == "Wait")
    wait["initially_visible_fields"][0].update(override)
    monkeypatch.setattr(kb, "_load", lambda k: data if k == "action_details" else KB._load(k))
    with pytest.raises(PadError):
        validate(kb, [WAIT])


def test_restored_markers_are_not_parameter_proof():
    rows = [{"action": "Wait"}]
    state = dict(actions=rows, action_count=1, complete_single_subflow=True)
    check = dict(matches=True, semantic_proof=validate(KB, [WAIT], rows))
    author = SimpleNamespace(guard=KBGuard(KB), created={1:(7, rows, [{}])}, restored={1: {}},
                             checkpoints=SimpleNamespace(inspect=lambda *a: check))
    args = author, 1, dict(process_created=7, pad_version="v"), "test", state
    assert existing(*args)["source"] == "checkpoint"
    check["semantic_proof"]["policy_digest"] = "stale"
    with pytest.raises(PadError):
        existing(*args)

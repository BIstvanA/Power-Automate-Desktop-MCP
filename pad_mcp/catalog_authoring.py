"""Compile exact catalog labels to supervised native draft bindings."""
from collections import Counter
from .authoring import fail
from .semantic import catalog, resolve
from .schema_registry import describe, inspect_schema, compile_inputs


def inventory(kb, offset, limit):
    records = catalog(kb)
    ids = [row["action_id"] for row in kb._load("actions")["records"]]
    actions = [describe(resolve(records, key)) for key in ids]
    return dict(total=len(actions), routes=dict(Counter(a["route"] for a in actions)),
                draft_with_inputs=sum(a["route"] == "native_draft" and bool(a["inputs"]) for a in actions),
                verification_counts=dict(Counter(a["verification"] for a in actions)),
                actions=actions[offset:offset+limit], offset=offset)


def author_action(editor, action_id, parameters, phase, hwnd, category_id, confirm):
    info = inspect_schema(editor.author.guard.kb, action_id)
    bindings = compile_inputs(info, parameters)
    entry = dict(name=info["name"], action_id=info["automation_id"], kb_action_id=info["action_id"])
    evidence = editor._draft_bindings_check(entry, bindings)
    if phase == "preview":
        return dict(**info, evidence=evidence, live_verified=False)
    if not hwnd or not confirm:
        fail("CONFIRM_REQUIRED", "Supply the designer handle and confirm the draft operation.")
    if info["route"] != "native_draft":
        from .authoring import ADAPTERS
        existing={"Set variable","Wait","Get current date and time","Generate random number","Display message"}
        if info["name"] not in ADAPTERS or info["name"] in existing:
            fail("ROUTE_REQUIRED", "Use pad_add_action for semantic actions or inspect manually.")
    if phase == "begin":
        if parameters:
            fail("BIND_AFTER_INSPECTION", "Supply parameters at commit after dialog inspection.")
        return editor.begin(hwnd, category_id or info["category"], info["action_id"], False, True)
    pending = editor.pending.get(hwnd, {}).get("entry", {})
    if phase != "commit" or any(pending.get(k) != v for k, v in entry.items()):
        fail("ACTION_IDENTITY_MISMATCH", "Begin this exact action in the same designer first.")
    return editor.commit(hwnd, bindings, False, True)

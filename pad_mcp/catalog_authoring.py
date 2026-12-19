"""Compile exact catalog labels to supervised native draft bindings."""
from collections import Counter
import re
from .authoring import ADAPTERS, fail
from .discovered import FieldBinding
from .semantic import catalog, resolve


def describe(item):
    name = item["display_name"]
    native = item["pad_automation_id"]
    adapter = ADAPTERS.get(name)
    if adapter and adapter[1] == native:
        route = "semantic"
    elif native.startswith("/") or item["verification_status"] == "blocked":
        route = "manual"
    elif (item.get("dialog_opened") and item.get("dialog_cancelled")
          and item.get("dialog_title") == name):
        route = "native_draft"
    else:
        route = "inspection_required"
    controls = []
    for group in ("initially_visible_fields", "initially_visible_boolean_options"):
        for field in item.get(group, []):
            op = {"ControlType.Edit": "text", "ControlType.ComboBox": "choice"}.get(
                field.get("control_type"))
            if group == "initially_visible_boolean_options":
                op = "toggle"
            label, aid = field["label"], field["ui_automation_id"]
            if not label or not aid or re.search(
                    r"password|credential|secret|token|api.?key|account|connection", label+" "+aid, re.I):
                continue
            if field.get("direction") == "output" or not op:
                continue
            controls.append(dict(name=label, automation_id=aid, operation=op))
    counts = Counter(c["name"] for c in controls)
    return dict(action_id=item["action_id"], name=name, category=item["category_name"],
                automation_id=native, route=route, verification=item["verification_status"],
                inputs=[c for c in controls if counts[c["name"]] == 1],
                ambiguous_labels=[k for k, n in counts.items() if n > 1])


def inventory(kb, offset, limit):
    records = catalog(kb)
    ids = [row["action_id"] for row in kb._load("actions")["records"]]
    actions = [describe(resolve(records, key)) for key in ids]
    return dict(total=len(actions), routes=dict(Counter(a["route"] for a in actions)),
                actions=actions[offset:offset+limit], offset=offset)


def author_action(editor, action_id, parameters, phase, hwnd, category_id, confirm):
    item = resolve(catalog(editor.author.guard.kb), action_id)
    info = describe(item)
    fields = {c["name"]: c for c in info["inputs"]}
    if len(parameters) > 200 or parameters.keys() - fields.keys():
        fail("UNDOCUMENTED_FIELD", "Use unique input labels returned by preview.")
    try:
        bindings = [FieldBinding(**fields[key], value=value) for key, value in parameters.items()]
    except ValueError:
        fail("INVALID_BINDING", "Invalid value for the documented control.")
    entry = dict(name=info["name"], action_id=info["automation_id"], kb_action_id=info["action_id"])
    evidence = editor._draft_bindings_check(entry, bindings)
    if phase == "preview":
        return dict(**info, evidence=evidence, live_verified=False)
    if not hwnd or not confirm:
        fail("CONFIRM_REQUIRED", "Supply the designer handle and confirm the draft operation.")
    if info["route"] != "native_draft":
        fail("ROUTE_REQUIRED", "Use pad_add_action for semantic actions or inspect manually.")
    if phase == "begin":
        if parameters:
            fail("BIND_AFTER_INSPECTION", "Supply parameters at commit after dialog inspection.")
        return editor.begin(hwnd, category_id or info["category"], info["action_id"], False, True)
    pending = editor.pending.get(hwnd, {}).get("entry", {})
    if phase != "commit" or any(pending.get(k) != v for k, v in entry.items()):
        fail("ACTION_IDENTITY_MISMATCH", "Begin this exact action in the same designer first.")
    return editor.commit(hwnd, bindings, False, True)

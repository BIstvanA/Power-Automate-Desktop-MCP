"""Semantic checks for the five observed native adapters. No raw values in evidence."""
import hashlib
import json
import re
from . import __version__
from .authoring import ADAPTERS, ActionSpec
from .models import PadError

OUTPUTS = {"Get current date and time": "CurrentDateTime",
           "Generate random number": "RandomNumber", "Display message": "ButtonPressed"}
AUTO = ("BooleanArgumentTemplateToggleButton", "Close message box automatically:")
REFERENCE = re.compile(r"%[^%\r\n]+%")
POLICY = "semantic-" + __version__


def reject(reason):
    raise PadError("KB_VERIFICATION_REQUIRED", reason)


def catalog(kb):
    try:
        index = kb._load("actions")["records"]
        details = kb._load("action_details")["actions"]
        by_id = {x["action_id"]: x for x in details}
        if not index or len(by_id) != len(details):
            reject("Empty index or ambiguous detail IDs.")
        result = {}
        for row in index:
            item = by_id.get(row["action_id"])
            if (item and item["display_name"] == row["name"]
                    and item["pad_automation_id"] == row["automation_id"]
                    and (row.get("category") or row.get("category_name")) == item.get("category_name")):
                for key in {row["name"], row["action_id"], row["automation_id"]}:
                    if key:
                        result.setdefault(key.casefold(), []).append(item)
        return result
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        reject("Action knowledge unavailable or malformed.")


def resolve(records, target):
    matches = records.get(target.casefold(), [])
    if len(matches) != 1:
        reject("Expected one exact documented action and matching detail record.")
    return matches[0]


def fields(item):
    return {(f["ui_automation_id"], f["label"]): f for group in
            ("initially_visible_fields", "initially_visible_boolean_options")
            for f in item.get(group, [])}


def validate(kb, specs, rows=None):
    records = catalog(kb)
    defined, evidence, docs = set(), [], []
    if rows is not None and len(rows) != len(specs):
        reject("Action count differs from the semantic plan.")
    for i, raw in enumerate(specs, 1):
        try:
            spec = ActionSpec.model_validate(raw)
        except ValueError:
            reject(f"Step {i}: invalid adapter parameters.")
        name, params = spec.action, spec.parameters
        item = resolve(records, ADAPTERS[name][1])
        if item["display_name"] != name or (rows is not None and rows[i-1]["action"] != name):
            reject(f"Step {i}: action identity changed.")
        known = fields(item)
        existing_five = set({"Set variable","Wait","Get current date and time","Generate random number","Display message"})
        for key, selector in ADAPTERS[name][2].items():
            if name not in existing_five:
                continue
            if key == "variable":  # PAD destination is an inline editor, absent from KB inputs.
                continue
            field = known.get(selector)
            if not field or field.get("direction") != "input" or field.get("control_type") != "ControlType.Edit":
                reject(f"Step {i}: missing documented input for {key}.")
            declared = str(field.get("data_type") or "").casefold()
            numeric = key in {"seconds", "minimum", "maximum"}
            allowed = {"number", "numeric", "integer", "numeric value"} if numeric else {"text", "string", "text value", "any"}
            if declared and declared not in allowed:
                reject(f"Step {i}: documented type differs for {key}.")
            if numeric:
                for bound in ("minimum", "maximum"):
                    limit = field.get(bound)
                    if limit is not None and (type(limit) not in (int, float) or
                            (int(params[key]) < limit if bound == "minimum" else int(params[key]) > limit)):
                        reject(f"Step {i}: documented numeric bound violated.")
            if not params[key].strip():
                reject(f"Step {i}: blank {key}.")
        if "auto_close_seconds" in params and AUTO not in known:
            reject(f"Step {i}: auto-close toggle is undocumented.")
        refs = set()
        for value in params.values():
            parts = re.findall(r"%([^%\r\n]+)%", value)
            for expression in parts:
                if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*(?:\[[^\]]+\])*", expression):
                    reject(f"Step {i}: unsupported or incomplete PAD expression.")
            remainder = REFERENCE.sub("", value)
            if "%" in remainder:
                reject(f"Step {i}: unsupported or incomplete PAD expression.")
            # Compare the root variable case-insensitively; member/index access
            # does not define a separate variable. Its value is checked natively.
            refs.update(expression.split(".", 1)[0].split("[", 1)[0].casefold()
                        for expression in parts)
            for expression in parts:
                for index in re.findall(r"\[([^\]]+)\]", expression):
                    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", index):
                        refs.add(index.casefold())
                    elif not re.fullmatch(r"[0-9]+|'[^']*'|\"[^\"]*\"", index):
                        reject(f"Step {i}: unsupported PAD index expression.")
        if refs - defined:
            reject(f"Step {i}: variable referenced before assignment.")
        if name == "Set variable":
            defined.add(params["variable"].casefold())
        elif "output_variable" in params:
            output_name=params["output_variable"].strip()
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", output_name):
                reject(f"Step {i}: invalid explicit output variable name.")
            defined.add(output_name.casefold())
        elif name in OUTPUTS:
            if not item.get("output_variables"):
                reject(f"Step {i}: output undocumented.")
            base = OUTPUTS[name].casefold()
            output, suffix = base, 2
            while output in defined:
                output = base + str(suffix)
                suffix += 1
            if rows is not None:
                # Bind only an independently visible output, never a substring of the message.
                candidates = [s for s in rows[i-1].get("visible_details", [])
                              if re.fullmatch(base + r"[0-9]*", s, re.I)]
                output = candidates[0].casefold() if len(candidates) == 1 else None
            if output:
                defined.add(output)
        docs.append(item)
        evidence.append({"step": i, "action_id": item["action_id"], "references": len(refs),
                         "auto_close": "auto_close_seconds" in params})
    return report(docs, evidence, "session" if rows is not None else "plan")


def report(docs, evidence, source):
    digest = hashlib.sha256(json.dumps([POLICY, docs], sort_keys=True).encode()).hexdigest()
    return {"ok": True, "kb_enforced": True, "kb_evidence": evidence,
            "policy_digest": digest, "source": source}


def existing(author, hwnd, meta, name, state, extra=None):
    if not state["complete_single_subflow"] or state["action_count"] != len(state["actions"]):
        reject("A complete single-subflow inventory is required.")
    rows = state["actions"]
    provenance = None if hwnd in getattr(author, "restored", {}) else author.created.get(hwnd)
    if not provenance or provenance[:2] != (meta["process_created"], rows):
        provenance = getattr(author, "drafts", {}).get(hwnd)
    if not rows or (provenance and provenance[:2] == (meta["process_created"], rows)):
        specs = provenance[2] if rows else []
        result = validate(author.guard.kb, specs, rows)
        if extra is not None:
            # Check the added step against observed outputs in the existing prefix.
            result = validate(author.guard.kb, [*specs, extra], rows + [{"action": extra.action}])
        return result
    records = catalog(author.guard.kb)
    docs = [resolve(records, row["action"]) for row in rows]
    if extra is not None:
        reject("Appending requires verified session parameters.")
    check = author.checkpoints.inspect(name, meta["pad_version"], rows)
    proof = check.get("semantic_proof")
    if not check["matches"] or not proof or proof.get("policy_digest") != report(docs, [], "checkpoint")["policy_digest"]:
        reject("No matching semantic checkpoint. Visible labels alone cannot verify parameters.")
    return {**proof, "source": "checkpoint"}


def bindings_check(kb, entry, bindings):
    item = resolve(catalog(kb), entry.get("action_id") or entry["name"])
    if item["display_name"] != entry["name"]:
        reject("Dialog identity mismatch.")
    known = fields(item)
    seen, enabled = set(), set()
    values = {}
    adapter = ADAPTERS.get(item["display_name"])
    for b in bindings:
        key = (b.automation_id, b.name)
        if key in seen:
            reject("Repeated field.")
        seen.add(key)
        if key == ("EditableTextBox", "Timeout") and item["display_name"] == "Display message":
            if AUTO not in enabled or b.operation != "text" or not re.fullmatch(r"[1-9]|[1-5][0-9]|60", b.value):
                reject("Timeout requires auto-close enabled first and 1-60 seconds.")
            continue
        field = known.get(key)
        if not field or field.get("direction") == "output" or "%" in b.value:
            reject("Undocumented field, output or unverifiable variable binding.")
        expected = {"ControlType.Edit":"text", "ControlType.ComboBox":"choice"}.get(field.get("control_type"))
        if field in item["initially_visible_boolean_options"]:
            expected = "toggle"
        if b.operation != expected:
            reject("Binding operation differs from documented control.")
        if adapter:
            for param, selector in adapter[2].items():
                if key == selector:
                    values[param] = b.value
        if b.operation == "toggle" and b.value == "on":
            enabled.add(key)
    if AUTO in enabled and ("EditableTextBox", "Timeout") not in seen:
        reject("Specify a timeout after enabling auto-close.")

    if item["display_name"] in {"Wait", "Generate random number"}:
        try:
            ActionSpec(action=item["display_name"], parameters=values)
        except ValueError:
            reject("Missing or invalid numeric adapter fields.")
    return [{"action_id": item["action_id"], "checked_bindings": len(bindings)}]

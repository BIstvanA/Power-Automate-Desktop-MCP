"""Read-only projection of PAD observations. No inferred parameter semantics."""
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


def schema(item, *, observed_version=None, requested_version=None, conditional=None):
    """Project legacy 1.0 action records without changing the source collection."""
    if item.get("schema_version") != "1.0":
        fail("UNSUPPORTED_SCHEMA_VERSION", "Expected action record format 1.0.")
    info = describe(item)
    parameters = []
    for group in ("initially_visible_fields", "initially_visible_boolean_options"):
        for field in item.get(group, []):
            parameter = {k: field.get(k) for k in (
                "label", "ui_automation_id", "control_type", "direction", "data_type",
                "required", "default_value", "allowed_values", "visible_initially",
                "verification_status", "description_or_help")}
            parameter["source_group"] = group
            parameters.append(parameter)
    inspected = bool(item.get("dialog_opened") and item.get("dialog_title") == info["name"])
    comparison = "unknown"
    if requested_version and observed_version:
        comparison = "same" if requested_version == observed_version else "different"
    return dict(**info, registry_version=1, source_version=item["schema_version"],
                observed_pad_version=observed_version, version_comparison=comparison,
                description=item.get("catalog_description"), parameters=parameters,
                outputs=item.get("output_variables"), selectors=item.get("selectors"),
                dependencies=item.get("dependencies"), conditional_observation=conditional,
                requirements=item.get("configuration_requirements"),
                limitations=item.get("limitations"), evidence_refs=item.get("evidence"),
                schema_evidence=dict(discovered=True, inspected=inspected, schema_verified=None,
                              authored=None, saved=None, reopened=None, executed=None,
                              version_compatibility=None),
                execution_eligible=False)


def inspect_schema(kb, target, requested_version=None):
    item = resolve(catalog(kb), target)
    try:
        version = kb._load("project").get("pad_version")
    except (OSError, ValueError):
        version = None
    try:
        conditions = kb._load("conditionals")["actions"]
    except (OSError, ValueError, KeyError):
        conditions = []
    matches = [c for c in conditions if c["action_id"] == item["action_id"]]
    if len(matches) > 1 or any(c[k] != item[k] for c in matches for k in
                              ("pad_automation_id", "category_name", "display_name")):
        fail("ACTION_IDENTITY_MISMATCH", "Ambiguous or conflicting conditional evidence.")
    return schema(item, observed_version=version, requested_version=requested_version,
                  conditional=matches[0] if matches else None)


def compile_inputs(info, parameters):
    fields = {c["name"]: c for c in info["inputs"]}
    if len(parameters) > 200 or parameters.keys() - fields.keys():
        fail("UNDOCUMENTED_FIELD", "Use unique input labels returned by preview.")
    for field in info["parameters"]:
        if field["direction"] == "output":
            continue
        label = field["label"]
        if field["required"] is True and label not in parameters:
            fail("MISSING_REQUIRED_FIELD", "A documented required input is missing.")
        allowed = field["allowed_values"]
        if label in parameters and isinstance(allowed, list) and parameters[label] not in allowed:
            fail("INVALID_BINDING", "Value outside documented choices.")
    try:
        return [FieldBinding(**fields[key], value=value) for key, value in parameters.items()]
    except ValueError:
        fail("INVALID_BINDING", "Invalid value for the documented control.")

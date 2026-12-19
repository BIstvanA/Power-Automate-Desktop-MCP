#!/usr/bin/env python3
"""Finalize portable Power Automate Desktop interface knowledge from observations.
The historical observed PAD version is NOT an execution requirement.
Paths are always relative to this script's parent directory.
"""
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parent.parent
INTF = ROOT / "02_interface"
URI = "https://json-schema.org/draft/2020-12/schema"

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))
def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
def md(path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines)+"\n", encoding="utf-8")
def relative(path, root=ROOT):
    return path.relative_to(root).as_posix()
def digest(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]
def scope_for(filename, rec):
    ancestors=rec.get("ancestor_ids") or []
    if "DesignerMainWindow" in ancestors or rec.get("automation_id")=="DesignerMainWindow":
        return "designer"
    if "ConsoleMainWindow" in ancestors or rec.get("automation_id")=="ConsoleMainWindow":
        return "console"
    prefix=filename.removeprefix("phase_02_")
    return "console" if prefix.startswith(("console","flows_","my_flows","shared_flows","new_flow","new_menu")) else "designer"

def build(root):
    folder=root/"02_interface"/"observations"
    if not folder.is_dir():
        raise ValueError("Missing portable observation directory")
    controls={}
    menu_sources=[]
    source_total=0
    countfiles=0
    for path in sorted(folder.glob("*.json")):
        doc=load(path)
        countfiles+=1
        if doc.get("version_is_execution_requirement") is not False:
            raise ValueError("Historical version used as execution gate: "+path.name)
        ver=doc.get("observed_version")
        if not ver:
            raise ValueError("Missing observation version: "+path.name)
        if path.stem=="phase_02_shortcuts_menus":
            menu_sources.extend((ver,m) for m in doc.get("records",[]))
            continue
        per_snapshot=Counter()
        for item in doc.get("records",[]):
            aid=item.get("automation_id")
            role=item.get("control_type")
            if not aid or not role:
                continue
            source_total+=1
            surf=scope_for(path.name,item)
            ancestors=item.get("ancestor_ids") or []
            identity=json.dumps([surf,ancestors,aid,role],separators=(",",":"),ensure_ascii=False)
            per_snapshot[identity]+=1
            rec=controls.setdefault(identity,{
                "record_id":"pad.ui."+digest(identity),
                "surface":surf,
                "locator":{"strategy":"automation_id_with_ancestor_scope","automation_id":aid,"control_type":role,
                           "ancestor_automation_ids":ancestors,"name_fallback":None,"resolve_at_runtime":True,"require_unique_match":True},
                "labels_observed":[],"versions_observed":[],"supported_patterns_observed":[],
                "observation_count":0,"ambiguous_in_observation":False,"behavior_tested":False,
                "verification_status":"historically_inspected","evidence":[]})
            rec["observation_count"]+=1
            for key, values in (("labels_observed",[item.get("name")] if item.get("name") else []),
                                ("versions_observed",[ver]),("supported_patterns_observed",item.get("patterns") or []),
                                ("evidence",[relative(path,root)])):
                for value in values:
                    if value is not None and value not in rec[key]:
                        rec[key].append(value)
        for key,number in per_snapshot.items():
            if number>1:
                controls[key]["ambiguous_in_observation"]=True
    gapfile=root/"02_interface"/"gap_inspections"/"context_and_settings.json"
    context_entries=[]
    if gapfile.exists():
        gap=load(gapfile)
        for group in gap["records"]:
            if group["status"]!="inspected":
                continue
            owner=group["trigger_automation_id"]
            for item in group["items"]:
                name=item.get("name")
                if not name or name=="[redacted]":
                    continue
                aid=item.get("automation_id")
                role=item.get("control_type") or "ControlType.MenuItem"
                identity=json.dumps(["designer",owner,aid,role,name],ensure_ascii=False)
                context_entries.append({
                    "record_id":"pad.ui.menu."+digest(identity),"surface":"designer",
                    "locator":{"strategy":"owner_scoped_menu_item","automation_id":aid,"control_type":role,
                               "ancestor_automation_ids":[owner],"name_fallback":name,"resolve_at_runtime":True,"require_unique_match":True},
                    "labels_observed":[name],"versions_observed":[gap["observed_version"]] if gap.get("observed_version") else [],
                    "supported_patterns_observed":[],"observation_count":1,"ambiguous_in_observation":False,
                    "behavior_tested":False,"verification_status":"historically_inspected","evidence":[relative(gapfile,root)],
                    "context_menu_owner":group["area"],"observed_enabled":item.get("enabled")})
    records=sorted([*controls.values(),*context_entries],key=lambda r:r["record_id"])
    if len({r["record_id"] for r in records})!=len(records):
        raise ValueError("Catalog IDs collide")
    versions=sorted({v for r in records for v in r["versions_observed"]})
    catalog={"schema_version":"1.0","catalog_type":"pad_interface_controls",
             "version_policy":"historical_evidence_only_not_execution_requirement",
             "runtime_policy":"discover_environment_then_validate_unique_selector_before_use",
             "historically_observed_versions":versions,"records":records,
             "limitations":["Selectors have only been inspected on one workstation",
                            "Some UI components are state-dependent or not instantiated",
                            "Generic Button IDs require parent hierarchy",
                            "UI language not independently verified",
                            "Settings page and populated action-row context menu remain unresolved"]}
    audit={"observation_files":countfiles,"historical_control_occurrences":source_total,
           "deduplicated_control_candidates":len(controls),"context_menu_entries":len(context_entries),
           "ambiguous_candidates":sum(bool(r["ambiguous_in_observation"]) for r in records)}
    return catalog,menu_sources,audit

def refs(catalog,surface,aid):
    return sorted(r["record_id"] for r in catalog["records"] if r["surface"]==surface and r["locator"]["automation_id"]==aid)

def navigation(catalog):
    # These are routing instructions only; they never execute.
    definitions=[
       ("pad.console.open_flows","Open Flows",["my flows","show flows","flow list"],"console","navigation_observed",
        [("select","FlowsTab","FlowsView")]),
       ("pad.console.shared_flows","Open shared flows",["shared with me","shared flows"],"console","navigation_observed",
        [("select","FlowsTab","FlowsView"),("select","SharedFlowsTab",None)]),
       ("pad.console.search_flows","Find flow",["search flow","locate desktop flow"],"console","controls_inspected",
        [("select","FlowsTab","FlowsView"),("inspect","SearchFlowTextField",None)]),
       ("pad.console.filter_flows","Filter flows",["filter by status","filter by modified","filter by tag"],"console","navigation_observed",
        [("select","FlowsTab","FlowsView"),("invoke","MyFlowsExpandCollapseFiltersSectionButton","FlowsTabStatusFilterDropDownButton")]),
       ("pad.console.new_flow_dialog","Open new flow dialog",["create flow","new desktop flow","flow name"],"console","dialog_observed",
        [("expand","CreateNewDropDownButton","CreateNewFlowDropDownButton"),("invoke","CreateNewFlowDropDownButton","NewFlowNameTextBox")]),
       ("pad.console.help","Open Help menu",["documentation","help menu"],"console","navigation_observed",
        [("expand","HelpButton","DocumentationMenuItem")]),
       ("pad.console.settings","Inspect Settings",["settings","preferences"],"console","blocked_settings_content",
        [("inspect","SettingsToggleButton",None)]),
       ("pad.designer.actions","Open Actions panel",["actions panel","action categories","find action"],"designer","controls_inspected",
        [("select","ActionsSidePanelItem","ActionsTreeView")]),
       ("pad.designer.search_actions","Search Actions",["search actions","find PAD action"],"designer","controls_inspected",
        [("select","ActionsSidePanelItem","SearchActionsSearchBox")]),
       ("pad.designer.workspace","Inspect flow workspace",["main subflow","workflow canvas","action list"],"designer","empty_sandbox_only",
        [("inspect","SubflowTabControl","ProgramItemsListBoxActions")]),
       ("pad.designer.variables","Open Variables panel",["variables","input variables","output variables"],"designer","navigation_observed",
        [("select","VariablesSidePanelItem","VariablesPanelTabControl")]),
       ("pad.designer.ui_elements","Open UI elements panel",["selectors","UI elements","UI repository"],"designer","navigation_observed",
        [("select","ControlsRepoSidePanelItem","AddControlButton")]),
       ("pad.designer.images","Open Images panel",["images","image repository"],"designer","navigation_observed",
        [("select","ImagesRepoSidePanelItem","ImagesRepositoryListBox")]),
       ("pad.designer.subflows","Open Subflows",["subflows","subflow menu"],"designer","navigation_observed",
        [("expand","SubFlowDropDownButton","SubFlowListView")]),
       ("pad.designer.new_subflow_dialog","Open new subflow dialog",["new subflow","create subflow"],"designer","dialog_inspected_cancelled",
        [("expand","SubFlowDropDownButton","SubFlowListNewSubFlowButton"),("invoke","SubFlowListNewSubFlowButton","SubFlowNameTextBox")]),
       ("pad.designer.view_menu","Open View menu",["view menu","show variables","show errors"],"designer","navigation_observed",
        [("expand","TopMenu_View","TopMenu_View_ShowVariables")]),
       ("pad.designer.variables_menu","Open Variables context menu",["variable context menu"],"designer","menu_inspected",
        [("select","VariablesSidePanelItem","VariablesContextButton"),("invoke","VariablesContextButton","VariablesContextMenuClearValuesMenuItem")]),
       ("pad.designer.images_menu","Open Images context menu",["image menu","add image folder"],"designer","menu_inspected",
        [("select","ImagesRepoSidePanelItem","ImagesContextButton"),("invoke","ImagesContextButton",None)]),
       ("pad.designer.action_row_menu","Inspect action-row context menu",["right click action","action context"],"designer","blocked_empty_sandbox",
        [("inspect","ProgramItemsListBoxActions",None)])
    ]
    intents=[]
    tokens=defaultdict(set)
    for iid,title,phrases,surface,status,steps in definitions:
        mapped=[]
        missing=set()
        for op,target,expected in steps:
            target_refs=refs(catalog,surface,target)
            expected_refs=refs(catalog,surface,expected) if expected else []
            if not target_refs:
                missing.add(target)
            if expected and not expected_refs:
                missing.add(expected)
            mapped.append({"operation":op,"target_automation_id":target,"target_record_ids":target_refs,
                           "expected_automation_id":expected,"expected_record_ids":expected_refs,
                           "runtime_resolution":"resolve_process_window_ancestor_scope_and_uniqueness",
                           "execute_automatically":False})
        if missing and not status.startswith("blocked"):
            status="partially_mapped_missing_observation"
        intents.append({"intent_id":iid,"title":title,"phrases":phrases,"surface":surface,"status":status,
                        "historical_version_is_execution_requirement":False,
                        "steps":mapped,"unresolved_controls":sorted(missing),
                        "side_effect_policy":"navigation_only_no_submit_no_flow_execution"})
        for phrase in [title,*phrases]:
            for token in re.findall("[a-z0-9]+",phrase.lower()):
                tokens[token].add(iid)
    return {"schema_version":"1.0","index_type":"semantic_interface_navigation",
            "version_policy":"historical_metadata_only_validate_current_installation",
            "runtime_validation_required":True,"intents":intents,
            "keyword_to_intent_ids":{k:sorted(v) for k,v in sorted(tokens.items())},
            "notes":["Non-executing routing index",
                     "Do not invoke commands or submit dialogs without separate authorization",
                     "Revalidate UI selectors for current PAD installation and state",
                     "Settings content and populated-action context menu are unresolved"]}

def shortcuts(menus):
    data={}
    for version,m in menus:
        for item in m.get("items") or []:
            name=item.get("name")
            text=item.get("accelerator_key")
            if not name or not text or name=="[redacted]":
                continue
            keys=text.removeprefix("Keyboard shortcut ").strip()
            key=(name,keys)
            r=data.setdefault(key,{"command":name,"keys":keys,"versions_observed":[],
                                   "observed_from_menus":[],"execution_tested":False,
                                   "verification_status":"accelerator_property_observed"})
            if version not in r["versions_observed"]:
                r["versions_observed"].append(version)
            if m.get("menu") and m["menu"] not in r["observed_from_menus"]:
                r["observed_from_menus"].append(m["menu"])
    return {"schema_version":"1.0","version_is_execution_requirement":False,
            "shortcuts":sorted(data.values(),key=lambda x:(x["command"],x["keys"])),
            "notes":["AcceleratorKey metadata observed; shortcuts were not executed"]}

def schema(title,required,properties,additional=False):
    return {"$schema":URI,"title":title,"type":"object","required":required,
            "properties":properties,"additionalProperties":additional}
def typ(t,**kwargs):
    return {"type":t,**kwargs}

def schemas():
    string=typ("string",minLength=1)
    strings=typ("array",items=typ("string"))
    nullable=typ(["string","null"])
    locator=schema("Portable locator",
        ["strategy","automation_id","control_type","ancestor_automation_ids","name_fallback","resolve_at_runtime","require_unique_match"],
        {"strategy":string,"automation_id":nullable,"control_type":string,"ancestor_automation_ids":strings,
         "name_fallback":nullable,"resolve_at_runtime":{"const":True},"require_unique_match":{"const":True}})
    record=schema("Historical interface control",
        ["record_id","surface","locator","labels_observed","versions_observed","supported_patterns_observed","observation_count",
         "ambiguous_in_observation","behavior_tested","verification_status","evidence"],
        {"record_id":string,"surface":{"enum":["console","designer"]},"locator":locator,
         "labels_observed":strings,"versions_observed":strings,"supported_patterns_observed":strings,
         "observation_count":typ("integer",minimum=1),"ambiguous_in_observation":typ("boolean"),
         "behavior_tested":{"const":False},"verification_status":string,"evidence":strings,
         "context_menu_owner":string,"observed_enabled":typ(["boolean","null"])})
    catalog=schema("Interface catalog",
        ["schema_version","catalog_type","version_policy","runtime_policy","historically_observed_versions","records","limitations"],
        {"schema_version":{"const":"1.0"},"catalog_type":{"const":"pad_interface_controls"},
         "version_policy":string,"runtime_policy":string,"historically_observed_versions":strings,
         "records":typ("array",items=record),"limitations":strings})
    step=schema("Navigation step",["operation","target_automation_id","target_record_ids",
                                  "expected_automation_id","expected_record_ids","runtime_resolution","execute_automatically"],
        {"operation":{"enum":["select","inspect","invoke","expand"]},"target_automation_id":string,
         "target_record_ids":strings,"expected_automation_id":nullable,"expected_record_ids":strings,
         "runtime_resolution":string,"execute_automatically":{"const":False}})
    intent=schema("Navigation intent",
        ["intent_id","title","phrases","surface","status","historical_version_is_execution_requirement",
         "steps","unresolved_controls","side_effect_policy"],
        {"intent_id":string,"title":string,"phrases":strings,"surface":{"enum":["console","designer"]},
         "status":string,"historical_version_is_execution_requirement":{"const":False},
         "steps":typ("array",items=step),"unresolved_controls":strings,"side_effect_policy":string})
    semantic=schema("Semantic navigation",
        ["schema_version","index_type","version_policy","runtime_validation_required","intents","keyword_to_intent_ids","notes"],
        {"schema_version":{"const":"1.0"},"index_type":{"const":"semantic_interface_navigation"},
         "version_policy":string,"runtime_validation_required":{"const":True},
         "intents":typ("array",items=intent),"keyword_to_intent_ids":typ("object",additionalProperties=strings),
         "notes":strings})
    shortcut=schema("Keyboard shortcuts",
        ["schema_version","version_is_execution_requirement","shortcuts","notes"],
        {"schema_version":{"const":"1.0"},"version_is_execution_requirement":{"const":False},
         "shortcuts":typ("array",items=schema("Shortcut",
            ["command","keys","versions_observed","observed_from_menus","execution_tested","verification_status"],
            {"command":string,"keys":string,"versions_observed":strings,"observed_from_menus":strings,
             "execution_tested":{"const":False},"verification_status":string})),"notes":strings})
    control_observation=schema("Captured UIA control",
        ["automation_id","ancestor_ids","control_type","name","patterns","verification_status","requires_runtime_unique_match"],
        {"automation_id":string,"ancestor_ids":strings,"control_type":string,"name":nullable,
         "patterns":typ("array",items=typ(["string","null"])),"verification_status":string,
         "requires_runtime_unique_match":{"const":True}})
    menu_observation=schema("Captured menu",
        ["menu","status","items"],
        {"menu":string,"status":string,"items":typ("array",items=schema("Captured menu item",
            ["name","automation_id","accelerator_key","access_key","enabled"],
            {"name":nullable,"automation_id":nullable,
             "accelerator_key":typ("string"),"access_key":typ("string"),"enabled":typ("boolean")}))})
    observation=schema("Historical observation",
        ["schema_version","observed_version","observed_at","source","version_is_execution_requirement","records","limitations"],
        {"schema_version":{"const":"1.0"},"observed_version":string,"observed_at":string,
         "source":string,"version_is_execution_requirement":{"const":False},
         "records":typ("array",items={"oneOf":[control_observation,menu_observation]}),"limitations":strings,
         "operation":typ(["object","null"])})
    context_item=schema("Context menu item",
        ["name","automation_id","control_type","enabled"],
        {"name":nullable,"automation_id":nullable,"control_type":string,"enabled":typ("boolean")})
    context_group=schema("Context menu group",
        ["area","status","menu_count","items","trigger_automation_id","action_taken"],
        {"area":string,"status":{"const":"inspected"},"menu_count":typ("integer",minimum=0),
         "items":typ("array",items=context_item),"trigger_automation_id":string,"action_taken":string})
    unresolved_group=schema("Unresolved Settings record",
        ["area","status","probe","reason","interaction","requires_further_method"],
        {"area":string,"status":{"const":"unresolved"},"probe":string,"reason":string,
         "interaction":string,"requires_further_method":string})
    gap=schema("Context gap observations",
        ["schema_version","observed_at","observed_version","version_is_execution_requirement","source","records","limitations"],
        {"schema_version":{"const":"1.0"},"observed_at":string,"observed_version":nullable,
         "version_is_execution_requirement":{"const":False},"source":string,
         "records":typ("array",items={"oneOf":[context_group,unresolved_group]}),
         "limitations":strings})
    index=typ("array",items=schema("Index entry",["id","observed_version","records","file"],
        {"id":string,"observed_version":string,"records":typ("integer",minimum=0),"file":string}))
    home_record=schema("Console home control",
        ["id","automation_id","control_type","ancestor_ids","supported_patterns","status","pad_version","interaction_tested"],
        {"id":string,"automation_id":string,"control_type":string,"ancestor_ids":strings,
         "supported_patterns":strings,"status":string,"pad_version":string,
         "interaction_tested":typ("boolean")},
        additional=True)
    home=schema("Historical console home",["schema_version","status","scope","records"],
        {"schema_version":string,"status":string,"scope":string,
         "records":typ("array",items=home_record)})
    map_schema=schema("Legacy navigation map",["status","entry","observed_targets","navigation_tested"],
        {"status":string,"entry":string,"observed_targets":strings,"navigation_tested":typ("boolean"),
         "evidence":strings,"pending":strings})
    qa=schema("Phase 02 validation",
        ["schema_version","checked_at","status","schema_count","validated_json_documents","errors",
         "local_relocation_simulation","real_second_pc_validation","catalog_count","shortcut_count","intent_count","remaining_gaps"],
        {"schema_version":{"const":"1.0"},"checked_at":string,"status":string,"schema_count":typ("integer"),
         "validated_json_documents":typ("integer"),"errors":strings,
         "local_relocation_simulation":string,"real_second_pc_validation":string,
         "catalog_count":typ("integer"),"shortcut_count":typ("integer"),"intent_count":typ("integer"),
         "remaining_gaps":strings})
    return {"interface_catalog.schema.json":catalog,"semantic_navigation.schema.json":semantic,
            "keyboard_shortcuts.schema.json":shortcut,"observation.schema.json":observation,
            "context_gaps.schema.json":gap,"observation_index.schema.json":index,
            "legacy_console_home.schema.json":home,"legacy_navigation_map.schema.json":map_schema,
            "phase02_qa.schema.json":qa}

def match_policy(versions,current_version):
    if current_version is None:
        return "runtime_unknown_targeted_revalidation"
    if current_version in versions:
        return "historically_observed_verify_actual_selectors"
    return "unobserved_version_verify_relevant_selectors_no_full_rediscovery"

def relocation_test(catalog,semantic):
    with tempfile.TemporaryDirectory(prefix="PADKB_portable_") as folder:
        root=Path(folder)/"another_PC_directory"/"PAD_KnowledgeBase"
        shutil.copytree(INTF/"observations",root/"02_interface"/"observations")
        gaps=INTF/"gap_inspections"
        if gaps.exists():
            shutil.copytree(gaps,root/"02_interface"/"gap_inspections")
        relocated,menus,_=build(root)
        routes=navigation(relocated)
        stable={r["record_id"] for r in catalog["records"]}=={r["record_id"] for r in relocated["records"]}
        stable=stable and {i["intent_id"] for i in semantic["intents"]}=={i["intent_id"] for i in routes["intents"]}
        not_known=match_policy(catalog["historically_observed_versions"],"synthetic_other_PAD_version")
        if not stable or not menus or not not_known.startswith("unobserved_version"):
            return False,"Relocation or mismatched-version safety check failed"
        return True,"Local relocation to different root passed; unseen version triggers selective validation"

def validate(catalog,semantic,sh,audit):
    from jsonschema import Draft202012Validator
    definitions=schemas()
    validators={}
    errors=[]
    for name,obj in definitions.items():
        try:
            Draft202012Validator.check_schema(obj)
            validators[name]=Draft202012Validator(obj)
        except Exception as exc:
            errors.append(f"Invalid schema {name}: {exc}")
    def which(p):
        if p.parent.name=="observations": return "observation.schema.json"
        if p.parent.name=="gap_inspections": return "context_gaps.schema.json"
        return {
            "OBSERVATION_INDEX.json":"observation_index.schema.json",
            "console_home.json":"legacy_console_home.schema.json",
            "navigation_map.json":"legacy_navigation_map.schema.json",
            "INTERFACE_CATALOG.json":"interface_catalog.schema.json",
            "SEMANTIC_NAVIGATION_INDEX.json":"semantic_navigation.schema.json",
            "KEYBOARD_SHORTCUTS.json":"keyboard_shortcuts.schema.json",
        }.get(p.name)
    documents=0
    for p in sorted(INTF.rglob("*.json")):
        if p.parent.name=="schemas" or p.name=="PHASE_02_VALIDATION_REPORT.json":
            continue
        name=which(p)
        if not name:
            errors.append("No registered schema for "+relative(p))
            continue
        try:
            obj=load(p)
            documents+=1
            for issue in validators[name].iter_errors(obj):
                errors.append(relative(p)+" "+str(list(issue.path))+" "+issue.message)
        except Exception as exc:
            errors.append(relative(p)+" "+str(exc))
    valid_ids={r["record_id"] for r in catalog["records"]}
    if len(valid_ids)!=len(catalog["records"]):
        errors.append("Catalog contains duplicate record IDs")
    for intent in semantic["intents"]:
        for step in intent["steps"]:
            if set(step["target_record_ids"]+step["expected_record_ids"])-valid_ids:
                errors.append("Broken record references: "+intent["intent_id"])
            if step["execute_automatically"]:
                errors.append("Unapproved automatic execution: "+intent["intent_id"])
    patterns=[
        re.compile(r"[A-Za-z]:[\\/](?:Users|Documents and Settings)[\\/]",re.I),
        re.compile(r"process:\d{2,}",re.I),
        re.compile(r'"(?:pid|window_handle|process_id)"\s*:\s*\d+',re.I),
    ]
    for p in sorted(INTF.rglob("*")):
        if p.suffix not in {".json",".md"} or p.parent.name=="schemas":
            continue
        contents=p.read_text(encoding="utf-8-sig")
        if any(regex.search(contents) for regex in patterns):
            errors.append("Machine-specific value leaked into "+relative(p))
    relocated,reltext=relocation_test(catalog,semantic)
    if not relocated:
        errors.append(reltext)
    report={
        "schema_version":"1.0","checked_at":datetime.now(timezone.utc).isoformat(),
        "status":"schema_validated_with_documented_gaps" if not errors else "validation_failed",
        "schema_count":len(validators),"validated_json_documents":documents,"errors":errors,
        "local_relocation_simulation":reltext,
        "real_second_pc_validation":"not_tested_second_computer_not_accessible",
        "catalog_count":len(catalog["records"]),"shortcut_count":len(sh["shortcuts"]),
        "intent_count":len(semantic["intents"]),
        "remaining_gaps":["Settings content not exposed in UI Automation",
                          "Populated action-row right-click context menu not inspected",
                          "Shortcut keys observed but not executed",
                          "No physical second-computer testing",
                          "PAD language not independently verified",
                          "Exact functional behavior must be validated before execution"],
    }
    Draft202012Validator(definitions["phase02_qa.schema.json"]).validate(report)
    return report

def checkpoint(report):
    if report["errors"]:
        return False
    root=ROOT/"00_project"
    state_path=root/"PROJECT_STATE.json"
    progress_path=root/"PROGRESS.json"
    state=load(state_path)
    progress=load(progress_path)
    state["completed_phases"]=sorted(set(state.get("completed_phases",[])+["02"]))
    state["completed_tasks"]=sorted(set(state.get("completed_tasks",[])+[f"02.{n:02}" for n in range(6,21)]))
    state["current_phase"]="02"
    state["current_task"]=None
    state["status"]="phase_02_completed_with_documented_gaps"
    state["pending_tasks"]=["03_action_catalog_discovery_not_started","settings_accessibility_follow_up",
                            "populated_action_row_context_menu_follow_up","actual_second_PC_validation_pending"]
    state["blocked_tasks"]=["Settings UI not exposed in current UIA inspection",
                           "Real second PC not accessible"]
    state["last_completed_action"]="Phase 02 portable catalog and semantic routing validated"
    state["next_recommended_action"]="Phase 03 requires separate authorization; retain Phase 02 gaps"
    state["last_updated"]=datetime.now(timezone.utc).isoformat()
    progress["phase_02"]="completed_with_documented_gaps"
    progress["phases_02_through_16"]="phase_02_completed_remainder_not_started"
    progress["updated"]=state["last_updated"]
    save(state_path,state)
    save(progress_path,progress)
    with (root/"CHANGELOG.md").open("a",encoding="utf-8") as f:
        f.write("\n- "+state["last_updated"]+": Phase 02 catalog deduplication, navigation indexing, schema validation and relocation simulation completed; external-PC and settings gaps retained.\n")
    return True

def main():
    catalog,menus,audit=build(ROOT)
    semantic=navigation(catalog)
    sh=shortcuts(menus)
    save(INTF/"INTERFACE_CATALOG.json",catalog)
    save(INTF/"SEMANTIC_NAVIGATION_INDEX.json",semantic)
    save(INTF/"KEYBOARD_SHORTCUTS.json",sh)
    for name,contract in schemas().items():
        save(INTF/"schemas"/name,contract)
    save(ROOT/"11_index"/"INTERFACE_INTENT_INDEX.json",
         {"schema_version":"1.0","source":"02_interface/SEMANTIC_NAVIGATION_INDEX.json",
          "intent_ids":[i["intent_id"] for i in semantic["intents"]],
          "version_policy":"historical_metadata_only_runtime_validation"})
    report=validate(catalog,semantic,sh,audit)
    save(INTF/"PHASE_02_VALIDATION_REPORT.json",report)
    lines=[
        "# Phase 02 — Portable application interface mapping",
        "",
        "**Status:** "+report["status"],
        "",
        "Historical PAD versions describe provenance only. No fixed UI version, process ID, window handle,",
        "username, installation path or screen coordinate is an execution requirement.",
        "",
        "## Consolidated results",
        "",
        "| Metric | Count |","|---|---:|",
        f"| Observed control occurrences | {audit['historical_control_occurrences']} |",
        f"| Deduplicated control records | {report['catalog_count']} |",
        f"| Added context-menu entries | {audit['context_menu_entries']} |",
        f"| Historically ambiguous selectors | {audit['ambiguous_candidates']} |",
        f"| Semantic intents | {report['intent_count']} |",
        f"| Observed unique shortcuts | {report['shortcut_count']} |",
        f"| Schemas checked | {report['schema_count']} |",
        f"| JSON documents validated | {report['validated_json_documents']} |",
        "",
        "## Phase 02 work",
        "",
        "| Task | Finding |","|---|---|",
        "| 02.06 | Flows and filters inspected and navigated |",
        "| 02.07 | New flow dialog inspected; isolated sandbox flow created |",
        "| 02.08 | Help menu mapped, Settings content unresolved |",
        "| 02.09 | Designer window inspected |",
        "| 02.10 | Designer toolbar inspected; no commands executed |",
        "| 02.11 | Actions panel inspected; exhaustive actions are Phase 03 |",
        "| 02.12 | Empty flow workspace inspected |",
        "| 02.13 | Variables panel inspected |",
        "| 02.14 | New subflow dialog opened and cancelled |",
        "| 02.15 | UI elements panel inspected |",
        "| 02.16 | Images panel inspected |",
        "| 02.17 | Context menu labels captured; action-row menu pending |",
        "| 02.18 | Keyboard accelerators extracted, not executed |",
        "| 02.19 | Core navigation routes mapped; no automatic execution |",
        "| 02.20 | Schema validation and same-PC relocation simulation performed |",
        "",
        "## Unresolved work",
        "",
        *["- "+gap for gap in report["remaining_gaps"]],
        "",
        "## Portability",
        "",
        "- Same-PC relocation test: "+report["local_relocation_simulation"],
        "- A real second-PC validation remains not tested and cannot be certified from one workstation.",
        "- A PAD version change triggers targeted selector checks, never automatic total rediscovery.",
        "- All navigation routes are non-executing instructions and require live uniqueness verification.",
        "",
        "## Files",
        "",
        "- INTERFACE_CATALOG.json: deduplicated control catalog.",
        "- SEMANTIC_NAVIGATION_INDEX.json: intent to navigation candidates.",
        "- KEYBOARD_SHORTCUTS.json: historical accelerator keys.",
        "- schemas/: JSON Schema contracts for interface artifacts.",
        "- PHASE_02_VALIDATION_REPORT.json: validation results.",
        "- observations/: version-tagged historical snapshots, not runtime requirements.",
        "- gap_inspections/: targeted UI menu observations.",
        "",
        "## Safety",
        "",
        "No production flows, PAD automation actions, or MCP source files were changed.",
        "The previously authorized isolated empty sandbox flow PAD_KB_TEST_SANDBOX remains available.",
    ]
    md(INTF/"PHASE_02_REPORT.md",lines)
    updated=checkpoint(report)
    print(json.dumps({"validation_status":report["status"],"schemas":report["schema_count"],
                      "validated_json":report["validated_json_documents"],
                      "deduplicated_records":report["catalog_count"],"raw_occurrences":audit["historical_control_occurrences"],
                      "context_entries":audit["context_menu_entries"],"semantic_intents":report["intent_count"],
                      "shortcuts":report["shortcut_count"],"errors":report["errors"],
                      "local_relocation":report["local_relocation_simulation"],
                      "physical_second_pc":report["real_second_pc_validation"],
                      "state_updated":updated},indent=2))
    if report["errors"]:
        raise SystemExit(2)

if __name__=="__main__":
    main()
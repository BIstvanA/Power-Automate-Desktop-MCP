#!/usr/bin/env python3
"""Build a version-independent historical PAD action catalog. No UI execution."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter, defaultdict
import json,re,hashlib
from jsonschema import Draft202012Validator
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def words(s):
 return [w.lower() for w in re.findall(r"[^\W_]+",s,flags=re.UNICODE) if len(w)>1]
def keywords(name,cat,sub,desc):
 candidates=[name,cat,sub or "",desc or ""]
 out=[]
 for v in candidates:
  if v and v.lower() not in out:out.append(v.lower())
 for v in candidates:
  for w in words(v):
   if w not in out:out.append(w)
 return out[:48]
def identity(path):return "pad.action."+hashlib.sha256("/".join(path).encode()).hexdigest()[:20]
def category_id(path):return "pad.category."+hashlib.sha256("/".join(path).encode()).hexdigest()[:20]
def build():
 primary=read(HERE/"phase03_observations.json")
 runs=[read(HERE/f) for f in ("phase03_coverage_check_previous.json","phase03_coverage_check.json")]
 if any(r["errors"] for r in runs):raise RuntimeError("UIA coverage errors present")
 if any(not r["top_level_counts_reconciled"] for r in runs):raise RuntimeError("Top-level coverage not reconciled")
 if any(not x["child_counts_match"] for r in runs for x in r["records"] if x["kind"]=="category"):
  raise RuntimeError("Direct-child category counts changed")
 cats=[[x for x in r["records"] if x["kind"]=="category"] for r in runs]
 acts=[[x for x in r["records"] if x["kind"]=="action"] for r in runs]
 csets=[{tuple(x["path"]) for x in xlist} for xlist in cats]
 asets=[{tuple(x["path"]) for x in xlist} for xlist in acts]
 if len(csets[0])!=len(cats[0]) or len(asets[0])!=len(acts[0]):raise RuntimeError("Duplicate category/action paths")
 if csets[0]!=csets[1] or asets[0]!=asets[1]:raise RuntimeError("Independent runs differ")
 old={(x["ui_id"],tuple(x["path"])) for x in primary["records"] if x["kind"]=="action"}
 new={(x["ui_id"],tuple(x["path"])) for x in acts[1]}
 if not old.issubset(new):raise RuntimeError("First discovery not covered by complete sweep")
 categories={}
 for x in cats[1]:
  p=tuple(x["path"])
  categories[p]={"category_id":category_id(p),"ui_automation_id":x["ui_id"],"display_name":x["name"],
    "parent_category_id":category_id(p[:-1]) if len(p)>1 else None,
    "path_automation_ids":list(p),"level":len(p),"description_observed":None,
    "action_count_direct":0,"action_count_recursive":0,"subcategory_count_direct":0,
    "observed_pad_versions":sorted({r["observed_version"] for r in runs}),
    "availability_observed":"present_in_current_actions_tree","verification_status":"inspected_repeated_consistent",
    "evidence":["03_actions/phase03_coverage_check_previous.json","03_actions/phase03_coverage_check.json"],
    "runtime_validation_required":True}
 for x in primary["records"]:
  p=tuple(x["path"])
  if x["kind"]=="category" and p in categories:
   categories[p]["description_observed"]=x.get("description") or None
 for p,cat in categories.items():
  if len(p)>1:categories[p[:-1]]["subcategory_count_direct"]+=1
 action_rows=[]
 for x in acts[1]:
  p=tuple(x["path"])
  parent=p[:-1]
  if parent not in categories:raise RuntimeError("Missing action parent: "+"/".join(p))
  category=categories[parent]
  top=categories[(p[0],)]
  sub=categories[parent]["display_name"] if len(parent)>1 else None
  desc=x.get("description") or None
  action_rows.append({
   "action_id":identity(p),"pad_automation_id":x["ui_id"],"display_name":x["name"],
   "category_id":top["category_id"],"category_name":top["display_name"],
   "subcategory_id":category["category_id"] if len(parent)>1 else None,
   "subcategory_name":sub,"category_path_ids":list(parent),
   "category_path_names":[categories[parent[:i]]["display_name"] for i in range(1,len(parent)+1)],
   "description_observed":desc,"search_keywords":keywords(x["name"],top["display_name"],sub,desc),
   "enabled_when_inspected":bool(x["enabled"]),
   "availability_observed":"present_enabled" if x["enabled"] else "present_disabled",
   "verification_status":"inspected_twice_not_configured_or_executed",
   "observed_pad_versions":sorted({r["observed_version"] for r in runs}),
   "evidence":["03_actions/phase03_coverage_check_previous.json","03_actions/phase03_coverage_check.json"],
   "runtime_validation_required":True,
   "limitations":["Description not exposed by UI Automation"] if not desc else []
  })
  category["action_count_direct"]+=1
  for i in range(1,len(parent)+1):categories[parent[:i]]["action_count_recursive"]+=1
 category_rows=sorted(categories.values(),key=lambda x:x["path_automation_ids"])
 action_rows.sort(key=lambda x:x["action_id"])
 top=[x for x in category_rows if x["level"]==1]
 if sum(x["action_count_recursive"] for x in top)!=len(action_rows):raise RuntimeError("Category count mismatch")
 if sum(x["action_count_direct"] for x in category_rows)!=len(action_rows):raise RuntimeError("Direct count mismatch")
 if sum(x["subcategory_count_direct"] for x in category_rows)!=len(category_rows)-len(top):raise RuntimeError("Subcategory count mismatch")
 metadata={
  "schema_version":"1.0","generated_at":datetime.now(timezone.utc).isoformat(),
  "version_policy":"historical_observation_only_never_a_fixed_execution_requirement",
  "runtime_policy":"discover_environment_then_validate_only_relevant_actions",
  "observed_pad_versions":sorted({r["observed_version"] for r in runs}),
  "coverage":"all_categories_accessible_in_current_actions_tree_repeated_sweep",
  "coverage_limitations":["Actions from other installations, licenses, extensions or UI states may differ",
   "Virtualized scroll coverage checked by two full UIA sweeps at 10-percent scroll intervals",
   "Descriptions are UIA HelpText only; missing descriptions are null",
   "No action dialogs configured, no actions executed, no license or connector availability proven",
   "Exact PAD UI language not independently verified"],
 }
 category_doc={**metadata,"catalog_type":"pad_action_categories",
  "main_category_count":len(top),"subcategory_count":len(category_rows)-len(top),
  "total_category_count":len(category_rows),"total_action_count":len(action_rows),"categories":category_rows}
 action_doc={**metadata,"catalog_type":"pad_actions","action_count":len(action_rows),"actions":action_rows}
 return category_doc,action_doc,runs,primary
def contracts():
 S={"type":"string","minLength":1}
 Str={"type":"array","items":S}
 N={"type":["string","null"]}
 base={"schema_version":{"const":"1.0"},"generated_at":S,"version_policy":{"const":"historical_observation_only_never_a_fixed_execution_requirement"},
       "runtime_policy":S,"observed_pad_versions":Str,"coverage":S,"coverage_limitations":Str,"catalog_type":S}
 category={"type":"object","additionalProperties":False,
 "required":["category_id","ui_automation_id","display_name","parent_category_id","path_automation_ids","level",
 "description_observed","action_count_direct","action_count_recursive","subcategory_count_direct",
 "observed_pad_versions","availability_observed","verification_status","evidence","runtime_validation_required"],
 "properties":{"category_id":S,"ui_automation_id":S,"display_name":S,"parent_category_id":N,
 "path_automation_ids":Str,"level":{"type":"integer","minimum":1},"description_observed":N,
 "action_count_direct":{"type":"integer","minimum":0},"action_count_recursive":{"type":"integer","minimum":0},
 "subcategory_count_direct":{"type":"integer","minimum":0},"observed_pad_versions":Str,
 "availability_observed":S,"verification_status":S,"evidence":Str,"runtime_validation_required":{"const":True}}}
 action={"type":"object","additionalProperties":False,
 "required":["action_id","pad_automation_id","display_name","category_id","category_name",
 "subcategory_id","subcategory_name","category_path_ids","category_path_names","description_observed",
 "search_keywords","enabled_when_inspected","availability_observed","verification_status",
 "observed_pad_versions","evidence","runtime_validation_required","limitations"],
 "properties":{"action_id":S,"pad_automation_id":S,"display_name":S,"category_id":S,"category_name":S,
 "subcategory_id":N,"subcategory_name":N,"category_path_ids":Str,"category_path_names":Str,
 "description_observed":N,"search_keywords":Str,"enabled_when_inspected":{"type":"boolean"},
 "availability_observed":S,"verification_status":S,"observed_pad_versions":Str,
 "evidence":Str,"runtime_validation_required":{"const":True},"limitations":Str}}
 def doc(title,extra,required):
  return {"$schema":"https://json-schema.org/draft/2020-12/schema","title":title,"type":"object",
          "additionalProperties":False,"required":list(base)+required,"properties":{**base,**extra}}
 counts={k:{"type":"integer","minimum":0} for k in ("main_category_count","subcategory_count","total_category_count","total_action_count")}
 return {
 "CATEGORY_CATALOG.schema.json":doc("PAD categories",{**counts,"categories":{"type":"array","items":category}},list(counts)+["categories"]),
 "ACTION_CATALOG.schema.json":doc("PAD actions",{"action_count":{"type":"integer","minimum":0},"actions":{"type":"array","items":action}},["action_count","actions"])
 }
def main():
 cat,act,runs,primary=build()
 for name,schema in contracts().items():
  Draft202012Validator.check_schema(schema)
  write(HERE/"schemas"/name,schema)
 errors=[]
 for name,obj,schema in (("CATEGORY_CATALOG.json",cat,"CATEGORY_CATALOG.schema.json"),("ACTION_CATALOG.json",act,"ACTION_CATALOG.schema.json")):
  issues=list(Draft202012Validator(contracts()[schema]).iter_errors(obj))
  errors.extend(f"{name}: {i.message}" for i in issues)
  if not issues:write(HERE/name,obj)
 if errors:raise RuntimeError("\n".join(errors))
 refs={c["category_id"] for c in cat["categories"]}
 for a in act["actions"]:
  if a["category_id"] not in refs or (a["subcategory_id"] and a["subcategory_id"] not in refs):
   raise RuntimeError("Unresolved category reference: "+a["action_id"])
 if len({a["action_id"] for a in act["actions"]})!=len(act["actions"]):raise RuntimeError("Duplicate stable action ID")
 missing=[a for a in act["actions"] if not a["description_observed"]]
 report={
 "schema_version":"1.0","checked_at":datetime.now(timezone.utc).isoformat(),
 "status":"validated_accessible_catalog_with_documented_limitations",
 "action_count":len(act["actions"]),"category_count":cat["total_category_count"],
 "main_category_count":cat["main_category_count"],"subcategory_count":cat["subcategory_count"],
 "run_action_counts":[r["recorded_actions"] for r in runs],
 "run_category_counts":[r["recorded_categories"] for r in runs],
 "identical_action_paths":True,"identical_category_paths":True,
 "all_top_level_counts_reconciled":True,"all_direct_child_counts_reconciled":True,
 "duplicate_action_ids":0,"duplicate_category_ids":0,
 "missing_descriptions":[{"action_id":a["action_id"],"display_name":a["display_name"]} for a in missing],
 "json_schema_count":len(contracts()),"schema_errors":errors,
 "version_is_execution_requirement":False,"actual_second_pc_validation":"not_tested",
 "action_configuration_or_execution":"not_performed",
 "evidence":["03_actions/phase03_observations.json","03_actions/phase03_coverage_check_previous.json","03_actions/phase03_coverage_check.json"]
 }
 write(HERE/"PHASE_03_VALIDATION_REPORT.json",report)
 lines=["# Phase 03 — Complete accessible PAD action catalog","","**Status:** Validated for the currently accessible Actions tree. Historical PAD version is metadata, not an execution requirement.","",
 "## Coverage","",
 "| Measure | Result |","|---|---:|",
 f"| Main categories | {cat['main_category_count']} |",
 f"| Subcategories | {cat['subcategory_count']} |",
 f"| Total categories | {cat['total_category_count']} |",
 f"| Actions | {len(act['actions'])} |",
 f"| Duplicate action IDs | 0 |",
 f"| Missing action descriptions | {len(missing)} |",
 f"| Independent scroll/virtualization sweeps | {len(runs)} |",
 "",
 "Two independent 10%-interval UI Automation scroll sweeps returned exactly the same 619 action paths and 91 category paths. All category child counts and top-level totals reconcile. The first 535-action enumeration missed 84 actions because its view was virtualized. Those 84 are now included.",
 "",
 "## Category totals","",
 "| Category | Direct and nested actions |","|---|---:|"]
 for c in cat["categories"]:
  if c["level"]==1:lines.append(f"| {c['display_name'].replace('|','/')} | {c['action_count_recursive']} |")
 lines.extend(["","## Limitations","",
 "- One action, **End**, exposes no HelpText description; recorded as null.",
 "- Availability is observed as visible/enabled in the Actions tree, not tested as executable or licensed.",
 "- Other PAD versions, installed components, accounts and locales may expose a different catalog.",
 "- No action configuration dialogs were opened; no PAD action was executed.",
 "- Real second-PC validation remains untested.",
 "",
 "## Artifacts","",
 "- CATEGORY_CATALOG.json and ACTION_CATALOG.json are portable, version-independent historical records.",
 "- schemas/ contains strict JSON Schema contracts.",
 "- PHASE_03_VALIDATION_REPORT.json provides evidence and reconciliation results.",
 "- Verify_Action_Coverage.ps1 repeats UIA enumeration without running actions.",
 "- Runtime agents must discover the current installation and validate only the relevant action selectors."])
 (HERE/"PHASE_03_REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
 idx=ROOT/"11_index"
 for name in ("MASTER_INDEX.json","INTENT_INDEX.json"):
  path=idx/name
  doc=read(path)
  recs=[r for r in doc.get("records",[]) if not str(r.get("id","")).startswith("pad.action.")]
  recs.extend([
   {"id":"pad.action.categories","type":"category_catalog","path":"03_actions/CATEGORY_CATALOG.json","status":"inspected_repeated_consistent","phase":"03","version_policy":"runtime_validation_required"},
   {"id":"pad.action.catalog","type":"action_catalog","path":"03_actions/ACTION_CATALOG.json","status":"inspected_repeated_consistent","phase":"03","version_policy":"runtime_validation_required"}])
  doc["records"]=recs
  write(path,doc)
 write(idx/"ACTION_SEARCH_INDEX.json",{"schema_version":"1.0","source":"03_actions/ACTION_CATALOG.json",
  "version_policy":"historical_metadata_only_runtime_validation",
  "records":[{"action_id":a["action_id"],"name":a["display_name"],"category":a["category_name"],"keywords":a["search_keywords"]} for a in act["actions"]]})
 state_path=ROOT/"00_project"/"PROJECT_STATE.json"
 state=read(state_path)
 state["completed_phases"]=sorted(set(state.get("completed_phases",[])+["03"]))
 state["completed_tasks"]=sorted(set(state.get("completed_tasks",[])+[f"03.{i:02}" for i in range(1,16)]))
 state["current_phase"]="03"
 state["current_task"]=None
 state["status"]="phase_03_completed_accessible_catalog_with_limitations"
 state["last_completed_action"]="Phase 03 action catalog validated, 619 accessible actions, 91 categories"
 state["next_recommended_action"]="Phase 04 only after separate authorization"
 state["pending_tasks"]=["04_next_phase_not_started","second_pc_validation_pending","End_action_helptext_missing","action_execution_and_configuration_not_tested"]
 state["last_updated"]=datetime.now(timezone.utc).isoformat()
 write(state_path,state)
 progress_path=ROOT/"00_project"/"PROGRESS.json"
 progress=read(progress_path)
 progress["phase_03"]="completed_accessible_catalog_with_limitations"
 progress["updated"]=state["last_updated"]
 write(progress_path,progress)
 with (ROOT/"00_project"/"CHANGELOG.md").open("a",encoding="utf-8") as f:
  f.write("\n- "+state["last_updated"]+": Phase 03 completed: 619 actions, 64 top-level categories, 27 subcategories; two virtualized scroll sweeps reconciled; schema validation passed. No action execution.\n")
 print(json.dumps({"status":report["status"],"actions":report["action_count"],"main_categories":report["main_category_count"],
 "subcategories":report["subcategory_count"],"schemas":report["json_schema_count"],"errors":report["schema_errors"],
 "missing_descriptions":report["missing_descriptions"],"checkpoint":state["status"]},indent=2))
if __name__=="__main__":main()

import pathlib,json,datetime,collections
root=pathlib.Path(r'releases\PowerAutomateMCP\PAD_KnowledgeBase')
folder=root/'05_conditional_parameters'
data=json.loads((folder/'CONDITIONAL_CANDIDATE_INVENTORY.json').read_text(encoding='utf-8-sig'))
items=data['candidates']
assert len(items)==93 and len(set(x['pad_automation_id'] for x in items))==93
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
summary=[]
for i in range(31):
 group=items[i*3:(i+1)*3]
 assert len(group)==3
 number=f'{i+1:03d}'
 rows=[]
 for x in group:
  controls=[]
  for kind,key in [('boolean','observed_boolean_controls'),('choice','observed_choice_controls')]:
   for control in x.get(key,[]):
    controls.append({'control_kind':kind,'label':control.get('label'),'ui_automation_id':control.get('ui_automation_id'),'description_or_help':control.get('description_or_help'),'initial_control_observed_in_phase04':True,'current_value':None,'dependent_fields':None,'conditional_behavior':'not_inspected','verified_state_transitions':[]})
  rows.append({'action_id':x['action_id'],'pad_automation_id':x['pad_automation_id'],'display_name':x['display_name'],'category_name':x['category_name'],'source_record':x['source_record'],'observed_initial_controls':controls,'conditional_states':[],'verification_status':'baseline_documented_conditional_states_unverified','limitations':['Initial controls are sourced from Phase 04; no option changes or dependent fields inspected in Phase 05.','Unknown values are null, not inferred empty or false.']})
 result={'phase':'05','batch':number,'generated_at':now,'status':'baseline_documented_interactive_conditional_inspection_pending','action_count':3,'initial_controls_count':sum(len(x['observed_initial_controls']) for x in rows),'verified_conditional_transitions':0,'evidence_basis':'04_actions/records; existing Phase 04 observations only','pad_dialogs_opened_in_this_batch':0,'pad_actions_executed':0,'actions':rows}
 (folder/f'BATCH_{number}_CONTROL_BASELINE.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
 summary.append({'batch':number,'actions':3,'controls':result['initial_controls_count'],'verified_transitions':0,'status':result['status']})
 manifest={'phase':'05','generated_at':now,'batches':summary,'total_batches':31,'total_actions':93,'total_initial_controls':sum(x['controls'] for x in summary),'verified_conditional_transitions':0,'scope':'Baseline extraction completed for 31 batches; interactive conditional discovery remains pending for all 93 actions.','safety':'No PAD dialogs opened, settings changed, flows modified or actions executed.'}
 (folder/'BATCHES_001_031_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
 checkpoint=json.loads((folder/'PHASE_05_CHECKPOINT.json').read_text(encoding='utf-8-sig'))
 checkpoint.update({'status':'all_31_batch_baselines_documented_conditional_ui_inspection_pending','last_baseline_batch':'031','baseline_batches_completed':31,'candidate_actions_baselined':93,'observed_initial_controls':manifest['total_initial_controls'],'verified_conditional_transitions':0,'interactive_batches_completed':0,'next_step':'Safely inspect conditional state transitions in Batch 001 with per-action sandbox checks, uniquely identifiable Cancel, and no sign-in or direct-insert interactions.','last_updated':now})
 (folder/'PHASE_05_CHECKPOINT.json').write_text(json.dumps(checkpoint,indent=2),encoding='utf-8')
 (folder/'PHASE_05_CHECKPOINT.md').write_text('# Phase 05 — Conditional parameter discovery\n\nAll **31 baseline batches** have been generated from the existing Phase 04 observations, covering **93 unique actions** and **'+str(manifest['total_initial_controls'])+' initially observed controls**.\n\n**Verified conditional state transitions: 0. Interactive configuration inspection is still pending for all 93 actions.**\n\nNo PAD action or flow was executed or modified. Do not equate baseline completion with Phase 05 verification.\n\nNext: safely inspect one dialog at a time, change relevant options, capture before/after UIA state, cancel, and check sandbox empty after each action.\n',encoding='utf-8')
 p=root/'00_project/PROGRESS.json';o=json.loads(p.read_text(encoding='utf-8-sig'));o['phase_05']='31_of_31_baselines_documented_interactive_conditional_discovery_pending';o['updated']=now;p.write_text(json.dumps(o,indent=2),encoding='utf-8')
 p=root/'00_project/PROJECT_STATE.json';o=json.loads(p.read_text(encoding='utf-8-sig'));o['current_task']='Phase 05: 31 baseline batches completed, interactive conditional inspection pending';o['last_completed_action']='Phase 05 31/31 batch control baselines generated for 93 actions';o['next_recommended_action']='Interactive conditional-state inspection Batch 001 with safe sandbox controls';o['last_updated']=now;p.write_text(json.dumps(o,indent=2),encoding='utf-8')
 print(json.dumps({'batches':31,'actions':93,'controls':manifest['total_initial_controls'],'verified_transitions':0,'first':summary[0],'last':summary[-1]},indent=2))

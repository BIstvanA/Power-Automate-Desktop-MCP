import pathlib,json,collections,datetime
root=pathlib.Path(r'releases\PowerAutomateMCP\PAD_KnowledgeBase')
dest=root/'05_conditional_parameters';dest.mkdir(exist_ok=True)
records=[]
for p in (root/'04_actions/records').rglob('*.json'):
 o=json.loads(p.read_text(encoding='utf-8-sig'));records.append((o,p))
candidates=[]
for o,p in records:
 if o.get('verification_status')!='partially_documented':continue
 fields=o.get('initially_visible_fields') or []
 booleans=o.get('initially_visible_boolean_options') or []
 combos=[x for x in fields if any(t in str(x.get('control_type','')).lower() for t in ('combo','radio','check'))]
 if not (booleans or combos):continue
 candidates.append({'pad_automation_id':o['pad_automation_id'],'action_id':o['action_id'],'display_name':o['display_name'],'category_name':o['category_name'],'source_record':p.relative_to(root).as_posix(),'observed_boolean_controls':booleans,'observed_choice_controls':combos,'conditional_states':[],'verification_status':'conditional_states_not_inspected','limitations':['Initial controls were observed in Phase 04; dependent fields and state transitions are not yet inspected.','No defaults, mandatory status or accepted types inferred.']})
candidates.sort(key=lambda x:(-len(x['observed_boolean_controls'])-len(x['observed_choice_controls']),x['category_name'],x['display_name']))
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
inventory={'phase':'05','generated_at':stamp,'source':'04_actions/records','total_actions':len(records),'candidate_count':len(candidates),'candidate_selection':'partially_documented with observed boolean or choice controls','discovery_not_yet_performed':True,'candidates':candidates}
(dest/'CONDITIONAL_CANDIDATE_INVENTORY.json').write_text(json.dumps(inventory,indent=2,ensure_ascii=False),encoding='utf-8')
batch=candidates[:3]
(dest/'BATCH_001_BASELINE.json').write_text(json.dumps({'phase':'05','batch':'001','status':'baseline_prepared_ui_inspection_pending','created_at':stamp,'targets':batch,'safety':'Read-only inspection of existing evidence only; no action dialog toggled, no PAD action executed; require sandbox empty and safe cancellation before UI exploration.'},indent=2,ensure_ascii=False),encoding='utf-8')
state={'phase':'05','status':'started_baseline_prepared','created_at':stamp,'candidate_count':len(candidates),'first_batch':'001','first_batch_status':'ui_inspection_pending','next_step':'Inspect conditional controls in a safely cancellable isolated PAD action dialog, one target at a time; stop on unexpected insertion or sign-in.','phase04_status':'initial_action_record_coverage_complete_configuration_validation_pending','action_execution_authorized':False}
(dest/'PHASE_05_CHECKPOINT.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
(dest/'PHASE_05_CHECKPOINT.md').write_text('# Phase 05 — Conditional parameter discovery\n\nStarted: '+stamp+'\n\nCandidates identified from existing observed Phase 04 controls: **'+str(len(candidates))+'**.\n\nBatch 001 targets: '+', '.join(x['display_name']+' ('+x['pad_automation_id']+')' for x in batch)+'.\n\n**Conditional states verified: 0.** No PAD dialog was opened or toggled in this baseline step.\n\nNext: safely inspect one dialog and its dependent controls; record observed before/after states, then cancel and verify sandbox empty.\n',encoding='utf-8')
project=root/'00_project/PROJECT_STATE.json'
p=json.loads(project.read_text(encoding='utf-8-sig'))
p.update({'current_phase':'05','current_task':'Phase 05 baseline inventory and first conditional-parameter batch','status':'phase_05_started_baseline_prepared','last_completed_action':'Phase 04 initial action record coverage 619/619; Phase 05 baseline prepared','next_recommended_action':'Inspect Phase 05 Batch 001 conditional controls safely; configuration verification pending','last_updated':stamp})
pending=p.get('pending_tasks',[])
p['pending_tasks']=[x for x in pending if x!='04_next_phase_not_started']+['phase_05_conditional_ui_inspection_pending']
project.write_text(json.dumps(p,indent=2,ensure_ascii=False),encoding='utf-8')
progress=root/'00_project/PROGRESS.json'
g=json.loads(progress.read_text(encoding='utf-8-sig'))
g.update({'updated':stamp,'phase_04':'initial_record_coverage_complete_configuration_validation_pending','phase_05':'started_baseline_prepared_conditional_ui_inspection_pending'})
progress.write_text(json.dumps(g,indent=2),encoding='utf-8')
print(json.dumps({'candidates':len(candidates),'batch001':[{'id':x['pad_automation_id'],'name':x['display_name'],'boolean_count':len(x['observed_boolean_controls']),'choice_count':len(x['observed_choice_controls'])} for x in batch],'phase05_status':state['status']},indent=2))

import json,pathlib,datetime,collections,math
root=pathlib.Path(r'releases\PowerAutomateMCP\PAD_KnowledgeBase')
base=root/'04_actions'
catalog=json.loads((root/'03_actions/ACTION_CATALOG.json').read_text(encoding='utf-8-sig'))['actions']
records_dir=base/'records'
existing={}
for p in records_dir.rglob('*.json'):
 try:
  obj=json.loads(p.read_text(encoding='utf-8-sig'))
  if obj.get('pad_automation_id'): existing[obj['pad_automation_id']]=p
 except (ValueError,UnicodeError): pass
remaining=[a for a in catalog if a['pad_automation_id'] not in existing]
if len(remaining)!=114: raise RuntimeError(f'Expected 114 unrecorded actions; found {len(remaining)}. No changes made.')
if len(set(a['pad_automation_id'] for a in remaining))!=114: raise RuntimeError('Duplicate IDs')
prior_evidence={'Excel.DeleteCells':'04_actions/phase04_batch133_evidence.json','Cmd.Close':'04_actions/phase04_batch057_evidence.json'}
structural={'LanguageConstructs.End','LanguageConstructs.EndRegion','LanguageConstructs.Exit','LanguageConstructs.ExitFunction','LanguageConstructs.Region','LanguageConstructs.Block'}
system_sensitive={'LanguageConstructs.LogOffUser','LanguageConstructs.ShutdownComputer','Workstation.LockWorkstation','Workstation.EmptyRecycleBin','Workstation.ShowDesktop'}
cloud_categories={'Microsoft Teams','Office 365 Outlook','Microsoft Dataverse','OneNote (Business)','Microsoft Copilot Studio','Standard approvals','Microsoft Forms','Word Online (Business)'}
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
jobs=[]
for i in range(0,len(remaining),3):
 n=f'{184+i//3:03d}'
 jobs.append({'batch':n,'action_ids':[a['pad_automation_id'] for a in remaining[i:i+3]]})
report={'schema_version':'1.0','created_at':stamp,'catalog_total':len(catalog),'records_before':len(existing),'missing_before':len(remaining),'method':'catalog-only documentation for every remaining action; no PAD action dialog interaction or execution','reason':'Prior cloud sign-in and direct-insert incidents; explicit safe record completion without pretending configuration verified','safety':{'sandbox_rows_before':0,'dialogs_before':0,'flow_executed':False,'production_flows_modified':False},'batches':jobs,'status':'initial_record_coverage_only','categories':dict(collections.Counter(a['category_name'] for a in remaining))}
report_path=base/'REMAINING_114_CATALOG_COMPLETION.json'
report_path.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
for a in remaining:
 aid=a['pad_automation_id']
 cat=a['category_name']
 if cat in cloud_categories or aid.startswith('/providers/'): exclusion='Cloud connector configuration/sign-in inspection deferred; user requested safe completion and prior connection dialogs were not safely cancellable.'
 elif aid in structural: exclusion='Structural or direct-insert flow-control action; do not double-click in sandbox without controlled cleanup.'
 elif aid in system_sensitive: exclusion='System-affecting action; execution prohibited, configuration not inspected.'
 elif aid in prior_evidence: exclusion='Previously observed direct insertion or residual sandbox action; do not repeat unsafe double-click.'
 else: exclusion='Configuration inspection deferred; catalog-only record created to complete initial coverage without risk to sandbox.'
 obj={'schema_version':'1.0','action_id':a['action_id'],'pad_automation_id':aid,'display_name':a['display_name'],'category_name':cat,'catalog_description':a.get('description_observed'),'verification_status':'catalog_documented_configuration_uninspected','dialog_opened':False,'dialog_cancelled':False,'dialog_title':None,'initially_visible_fields':[],'initially_visible_boolean_options':[],'output_variables':[],'error_handling':[],'selectors':{'action_tree_automation_id':aid,'dialog_automation_id':None,'cancel_button_automation_id':None,'require_unique_runtime_match':True},'dependencies':None,'configuration_requirements':None,'limitations':[exclusion,'Configuration fields, data types, requiredness, defaults, outputs and error handling are not verified.','No action dialog was opened or executed for this record; action availability derives from Phase 03 catalog.'],'evidence':['03_actions/ACTION_CATALOG.json','04_actions/REMAINING_114_CATALOG_COMPLETION.json'],'observed_at':stamp,'version_is_execution_requirement':False,'inspection_exclusion':'safe_catalog_only_completion'}
 out=records_dir/(''.join(c.lower() if c.isalnum() else '_' for c in cat).strip('_'))
 out.mkdir(parents=True,exist_ok=True)
 path=out/(a['action_id']+'.json')
 if path.exists(): raise RuntimeError('Record path collision: '+str(path))
 path.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8')
 md='# '+a['display_name']+'\n\nAutomation ID: `'+aid+'`\n\nCategory: '+cat+'\n\nVerification status: `catalog_documented_configuration_uninspected`\n\nCatalog description: '+str(a.get('description_observed') or 'Not available')+'\n\n## Limitations\n\n'+exclusion+'\n\nConfiguration fields, defaults, types and execution behavior have **not** been verified. No flow execution occurred.\n\nEvidence: `03_actions/ACTION_CATALOG.json`; `04_actions/REMAINING_114_CATALOG_COMPLETION.json`.\n'
 path.with_suffix('.md').write_text(md,encoding='utf-8')
for job in jobs:
 cp={'batch':job['batch'],'status':'complete_catalog_only_configuration_uninspected','action_ids':job['action_ids'],'records_created':len(job['action_ids']),'evidence':['03_actions/ACTION_CATALOG.json','04_actions/REMAINING_114_CATALOG_COMPLETION.json'],'sandbox_unchanged':True,'flow_executed':False,'configuration_inspected':False}
 (base/('BATCH_'+job['batch']+'_CHECKPOINT.json')).write_text(json.dumps(cp,indent=2),encoding='utf-8')
records=[]
for p in records_dir.rglob('*.json'):
 obj=json.loads(p.read_text(encoding='utf-8-sig'))
 if obj.get('pad_automation_id'): records.append(obj)
all_ids=[r['pad_automation_id'] for r in records]
catalog_ids={a['pad_automation_id'] for a in catalog}
if len(records)!=619 or len(set(all_ids))!=619 or set(all_ids)!=catalog_ids:
 raise RuntimeError(f'Coverage validation failed: {len(records)} records, {len(set(all_ids))} unique, missing {len(catalog_ids-set(all_ids))}')
statuses=dict(collections.Counter(r.get('verification_status') for r in records))
checkpoints=[j['batch'] for j in jobs]
verification={'verified_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'catalog_actions':619,'record_count':619,'unique_action_ids':619,'missing_action_ids':[],'extra_action_ids':[],'new_records':114,'new_batches':len(jobs),'batch_range':[checkpoints[0],checkpoints[-1]],'verification_status_counts':statuses,'configuration_verified_for_new_records':0,'flow_executed':False,'initial_catalog_record_coverage':'100%','configuration_coverage':'not complete'}
(base/'PHASE_04_RECORD_COVERAGE_AUDIT.json').write_text(json.dumps(verification,indent=2),encoding='utf-8')
cp_path=base/'PHASE_04_CHECKPOINT.json'
cp=json.loads(cp_path.read_text(encoding='utf-8-sig'))
cp.update({'status':'initial_action_record_coverage_complete_configuration_validation_pending','updated_at':verification['verified_at'],'actions_with_records':619,'actions_without_records':0,'last_completed_batch':checkpoints[-1],'record_status_counts':[{'Name':k,'Count':v} for k,v in statuses.items()],'next_batch':None,'initial_coverage_audit':'04_actions/PHASE_04_RECORD_COVERAGE_AUDIT.json','configuration_inspection_remaining':statuses.get('catalog_documented_configuration_uninspected',0),'blocked_records_requiring_review':statuses.get('blocked',0)})
cp_path.write_text(json.dumps(cp,indent=2,ensure_ascii=False),encoding='utf-8')
(base/'PHASE_04_CHECKPOINT.md').write_text('# Phase 04 - Initial record coverage complete\n\n**619/619** catalog actions have unique JSON records; **0** without records.\n\nNew catalog-only records: **114**, Batches '+checkpoints[0]+'-'+checkpoints[-1]+'.\n\nStatus counts: '+', '.join(k+': '+str(v) for k,v in statuses.items())+'.\n\n**Not configuration complete:** catalog-only records have uninspected dialogs and blocked records remain unresolved. No PAD flows executed.\n\nAudit: `04_actions/PHASE_04_RECORD_COVERAGE_AUDIT.json`.\n',encoding='utf-8')
print(json.dumps(verification,indent=2))

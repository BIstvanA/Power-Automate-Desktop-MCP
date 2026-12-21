from pathlib import Path
import json,re,datetime,sys
root=Path(__file__).resolve().parent.parent
out=root/'04_actions'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
catalog=load(root/'03_actions'/'ACTION_CATALOG.json')
batch=sys.argv[1]
evidence=load(out/('phase04_batch'+batch+'_evidence.json'))
actions={a['pad_automation_id']:a for a in catalog['actions']}
category=evidence['category']
folder=out/'records'/re.sub(r'[^a-z0-9]+','_',category.lower()).strip('_')
folder.mkdir(parents=True,exist_ok=True)
manifest=[]
for result in evidence['results']:
 key=result['automation_id']
 a=actions[key]
 controls=result['dialog']['elements'] if result['dialog'] else []
 fields=[]
 for i,c in enumerate(controls):
  if c['role']!='ControlType.Edit' or c['id'] not in ('EditableTextBox','VariableEditableTextBox','ActionDialogVariableEditableTextBox'):continue
  label=c['name'] or None
  if not label and c['id']=='ActionDialogVariableEditableTextBox':label='Produced variable (label not exposed)'
  nearby=[p for p in controls[max(0,i-3):i] if p['role']=='ControlType.Text' and p['id']=='LabelTextArgumentTextBlock']
  if nearby:label=nearby[-1]['name'].rstrip(':')
  is_output=c['id']!='EditableTextBox'
  fields.append({'label':label,'ui_automation_id':c['id'],'control_type':c['role'],
    'description_or_help':c['help'] or None,'direction':'output' if is_output else 'input',
    'data_type':None,'default_value':None,'required':None,'visible_initially':True,
    'verification_status':'control_observed_type_default_required_unknown'})
 toggles=[{'label':c['name'] or None,'ui_automation_id':c['id'],'description_or_help':c['help'] or None,
           'default_value':None,'required':None,'verification_status':'observed_state_not_read'} for c in controls if c['id']=='BooleanArgumentTemplateToggleButton']
 errors=[{'ui_automation_id':c['id'],'label':c['name'],'details_inspected':False} for c in controls if c['id']=='ExceptionHandlingToggleButton']
 status='partially_documented' if result['status']=='dialog_inspected' and result['cancelled'] else 'blocked'
 record={'schema_version':'1.0','action_id':a['action_id'],'pad_automation_id':key,
 'display_name':a['display_name'],'category_name':a['category_name'],
 'catalog_description':a['description_observed'],'verification_status':status,
 'dialog_opened':result['status']=='dialog_inspected','dialog_cancelled':result['cancelled'],
 'dialog_title':result['dialog']['name'] if result['dialog'] else None,
 'initially_visible_fields':fields,'initially_visible_boolean_options':toggles,
 'output_variables':[f for f in fields if f['direction']=='output'],
 'error_handling':errors,'selectors':{'action_tree_automation_id':key,'dialog_automation_id':result['dialog']['id'] if result['dialog'] else None,'cancel_button_automation_id':'ActionDialogButtonCloseButton' if result['cancelled'] else None,'require_unique_runtime_match':True},
 'dependencies':None,'configuration_requirements':None,
 'limitations':['Data types, requiredness and default values were not independently read from the initial UIA tree',
 'Only initially visible controls inspected; no advanced panels or errors expanded',
 'No action saved or executed; behavior unverified'],
 'evidence':['03_actions/ACTION_CATALOG.json','04_actions/phase04_batch'+batch+'_evidence.json'],
 'observed_at':result['observed_at'],'version_is_execution_requirement':False}
 fname=re.sub(r'[^a-z0-9]+','_',key.lower()).strip('_')
 path=folder/(fname+'.json')
 path.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 md=['# '+a['display_name'],'','**Status:** '+status,'','**Catalog description:** '+(a['description_observed'] or 'Not exposed'),'',
 '## Initially visible fields','','| Label | Direction | Control ID | Help | Type / default / required |','|---|---|---|---|---|']
 for f in fields:md.append('| '+(f['label'] or 'Unknown')+' | '+f['direction']+' | '+f['ui_automation_id']+' | '+(f['description_or_help'] or 'Not exposed').replace('|','/')+' | Not verified |')
 md+=['','## Boolean options','','; '.join(x['label'] or 'Unknown' for x in toggles) if toggles else 'None exposed.','','## Error handling','','On error control observed; not expanded.' if errors else 'No error-handling control exposed initially.','','## Evidence and limits','','Dialog opened in isolated PAD_KB_TEST_SANDBOX and cancelled. No action saved or executed. Required fields, types, defaults and dependencies remain unknown.','']
 (folder/(fname+'.md')).write_text('\n'.join(md),encoding='utf-8')
 manifest.append({'action_id':a['action_id'],'pad_automation_id':key,'name':a['display_name'],'status':status,'json_path':path.relative_to(root).as_posix(),'fields':len(fields),'toggles':len(toggles),'dialog_cancelled':result['cancelled']})
report={'schema_version':'1.0','phase':'04','batch':batch,'category':category,'actions_in_batch':len(manifest),'records':manifest,'completed':sum(x['status']=='documented_verified' for x in manifest),'partially_documented':sum(x['status']=='partially_documented' for x in manifest),'blocked':sum(x['status']=='blocked' for x in manifest),'action_execution':'none','production_flows_modified':False,'next_action':'Continue next catalog actions in authorized batches'}
(out/('BATCH_'+batch+'_CHECKPOINT.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
state_path=root/'00_project'/'PROJECT_STATE.json'
state=load(state_path)
state['current_phase']='04'
state['current_task']=category+' category documentation in progress'
state['status']='phase_04_in_progress'
state['last_completed_action']='Phase 04 '+category+' batch '+batch+': configuration records'
state['last_updated']=datetime.datetime.now(datetime.timezone.utc).isoformat()
state['next_recommended_action']='Continue remaining catalog actions; inspect defaults and requiredness when safely observable'
state_path.write_text(json.dumps(state,indent=2)+'\n',encoding='utf-8')
progress_path=root/'00_project'/'PROGRESS.json'
progress=load(progress_path)
progress['phase_04']='in_progress_'+category.lower().replace(' ','_')+'_batch_'+batch
progress_path.write_text(json.dumps(progress,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'batch':report['batch'],'count':len(manifest),'partial':report['partially_documented'],'blocked':report['blocked'],'names':[x['name'] for x in manifest]},indent=2))
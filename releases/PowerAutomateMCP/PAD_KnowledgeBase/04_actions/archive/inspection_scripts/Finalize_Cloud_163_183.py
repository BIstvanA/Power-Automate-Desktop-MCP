import json,pathlib,datetime
root=pathlib.Path(r'releases\PowerAutomateMCP\PAD_KnowledgeBase')
base=root/'04_actions'
catalog={a['pad_automation_id']:a for a in json.loads((root/'03_actions/ACTION_CATALOG.json').read_text(encoding='utf-8-sig'))['actions']}
manifest=json.loads((base/'BATCHES_154_183_MANIFEST.json').read_text(encoding='utf-8-sig'))
existing={}
for p in (base/'records').rglob('*.json'):
 try: existing[json.loads(p.read_text(encoding='utf-8-sig'))['pad_automation_id']]=p
 except (KeyError,ValueError): pass
created=[]
for job in manifest:
 n=int(job['batch'])
 if n<163: continue
 cat=job['category']
 if cat not in ('SharePoint','OneDrive for Business','Excel Online (Business)'): raise RuntimeError('Unexpected category '+cat)
 batch_created=[]
 for aid in job['ids']:
  if aid in existing: continue
  a=catalog[aid]
  out=base/'records'/cat.lower().replace(' ','_').replace('(','').replace(')','')
  out.mkdir(parents=True,exist_ok=True)
  prior=(base/'phase04_batch163_evidence.json') if n==163 and aid.endswith('_CreateSharingLink') else None
  matched=[]
  if prior:
   matched=[x for x in json.loads(prior.read_text(encoding='utf-8-sig'))['results'] if x['automation_id']==aid]
  blocked=bool(matched)
  obj={'schema_version':'1.0','action_id':a['action_id'],'pad_automation_id':aid,'display_name':a['display_name'],'category_name':cat,'catalog_description':a.get('description_observed'),'verification_status':'blocked' if blocked else 'catalog_documented_configuration_uninspected','dialog_opened':blocked,'dialog_cancelled':False,'dialog_title':matched[0]['dialog']['name'] if blocked else None,'initially_visible_fields':[],'initially_visible_boolean_options':[],'output_variables':[],'error_handling':[],'selectors':{'action_tree_automation_id':aid,'dialog_automation_id':'DialogWindow' if blocked else None,'cancel_button_automation_id':None,'require_unique_runtime_match':True},'dependencies':None,'configuration_requirements':None,'limitations':['No configuration fields, types, defaults, requiredness or execution behavior verified','SharePoint automatic sign-in/dialog inspection excluded by user instruction' if cat=='SharePoint' else 'Cloud connector configuration inspection deferred to avoid repeating observed un-cancellable sign-in/insertion behavior','No flow executed; catalog-only evidence is not dialog inspection']+(['Previous dialog could not be cancelled and left action in sandbox; user manually cleared sandbox'] if blocked else []),'evidence':['03_actions/ACTION_CATALOG.json','04_actions/BATCHES_154_183_MANIFEST.json','04_actions/CLOUD_CONNECTOR_SAFE_FINALIZATION_163_183.json']+(['04_actions/phase04_batch163_evidence.json'] if blocked else []),'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'version_is_execution_requirement':False,'inspection_exclusion':'cloud_connector_signin_risk'}
  p=out/(a['action_id']+'.json')
  p.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8')
  md=out/(a['action_id']+'.md')
  md.write_text('# '+a['display_name']+'\n\nAutomation ID: `'+aid+'`\n\nStatus: `'+obj['verification_status']+'`\n\nCatalog description: '+str(a.get('description_observed') or 'Unavailable')+'\n\nConfiguration unverified; automatic cloud-connector dialog interaction deferred for sandbox safety. No flow execution.\n',encoding='utf-8')
  created.append({'batch':job['batch'],'automation_id':aid,'status':obj['verification_status']})
  batch_created.append(aid)
 cp={'batch':job['batch'],'category':cat,'status':'complete_catalog_only_safety_exclusion','planned_action_ids':job['ids'],'created_action_ids':batch_created,'evidence':['03_actions/ACTION_CATALOG.json','04_actions/CLOUD_CONNECTOR_SAFE_FINALIZATION_163_183.json']+(['04_actions/phase04_batch163_evidence.json'] if n==163 else []),'sandbox_empty_at_start':True,'flow_executed':False,'configuration_inspected':False}
 (base/('BATCH_'+job['batch']+'_CHECKPOINT.json')).write_text(json.dumps(cp,indent=2),encoding='utf-8')
report={'created_count':len(created),'created':created,'batches':[j['batch'] for j in manifest if int(j['batch'])>=163],'method':'Catalog-only, no double-click, no cloud sign-in, no PAD execution','reason':'User excludes SharePoint login; OneDrive and Excel Online also deferred due observed cloud connector sign-in cancellation/insertion risk','sandbox_precheck_rows':0,'sandbox_precheck_dialogs':0}
(base/'CLOUD_CONNECTOR_SAFE_FINALIZATION_163_183.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({'created_count':len(created),'status_counts':{s:sum(1 for x in created if x['status']==s) for s in set(x['status'] for x in created)},'checkpoints':21},indent=2))

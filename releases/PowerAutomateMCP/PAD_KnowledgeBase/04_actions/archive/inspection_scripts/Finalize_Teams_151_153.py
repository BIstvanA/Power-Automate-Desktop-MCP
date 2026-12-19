import json, pathlib, datetime
root=pathlib.Path(r'releases\PowerAutomateMCP\PAD_KnowledgeBase')
base=root/'04_actions'
catalog=json.loads((root/'03_actions/ACTION_CATALOG.json').read_text(encoding='utf-8-sig'))['actions']
records=list((base/'records').rglob('*.json'))
known={json.loads(p.read_text(encoding='utf-8-sig')).get('pad_automation_id') for p in records}
manifest=json.loads((base/'BATCHES_124_153_MANIFEST.json').read_text(encoding='utf-8-sig'))
target=[(j['batch'],aid) for j in manifest if int(j['batch'])>=151 for aid in j['ids']]
target_ids={aid for _,aid in target}
cat={a['pad_automation_id']:a for a in catalog}
out=base/'records'/'microsoft_teams'
out.mkdir(parents=True,exist_ok=True)
created=[]
for batch,aid in target:
 if aid in known: continue
 a=cat[aid]
 name=a['display_name']
 obj={'schema_version':'1.0','action_id':a['action_id'],'pad_automation_id':aid,'display_name':name,'category_name':a['category_name'],'catalog_description':a.get('description_observed'),'verification_status':'catalog_documented_configuration_uninspected','dialog_opened':False,'dialog_cancelled':False,'dialog_title':None,'initially_visible_fields':[],'initially_visible_boolean_options':[],'output_variables':[],'error_handling':[],'selectors':{'action_tree_automation_id':aid,'dialog_automation_id':None,'cancel_button_automation_id':None,'require_unique_runtime_match':True},'dependencies':None,'configuration_requirements':None,'limitations':['Microsoft Teams connector may require sign-in; automatic dialog inspection excluded by user instruction','Configuration controls, types, defaults and execution behavior unverified','No action inserted, saved or executed for this record'],'evidence':['03_actions/ACTION_CATALOG.json','04_actions/BATCHES_124_153_MANIFEST.json'],'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'version_is_execution_requirement':False,'inspection_exclusion':'Teams sign-in safety exclusion'}
 if aid.endswith('_AddSectionItem'):
  ev=json.loads((base/'phase04_batch152_evidence.json').read_text(encoding='utf-8-sig'))
  matches=[r for r in ev['results'] if r['automation_id']==aid]
  if matches:
   obj['verification_status']='blocked'
   obj['dialog_opened']=True
   obj['dialog_title']=matches[0]['dialog']['name']
   obj['evidence'].append('04_actions/phase04_batch152_evidence.json')
   obj['limitations'].append('Sign-in dialog had no identifiable Cancel; user manually cleared sandbox')
 fn=out/(a['action_id']+'.json')
 fn.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8')
 md=out/(a['action_id']+'.md')
 md.write_text('# '+name+'\n\nAutomation ID: `'+aid+'`\n\nStatus: `'+obj['verification_status']+'`\n\nCatalog description: '+str(a.get('description_observed') or 'Unavailable')+'\n\nConfiguration unverified. Automatic Microsoft Teams sign-in inspection excluded for sandbox safety. No flow execution.\n',encoding='utf-8')
 created.append({'batch':batch,'id':aid,'status':obj['verification_status']})
report={'created':created,'count':len(created),'exclusion':'No Teams action was double-clicked during catalog-only documentation','note':'Batch 151 and 152 contain partial prior UI evidence; all other listed records catalog only'}
(base/'TEAMS_SIGNIN_EXCLUSION_151_153.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))

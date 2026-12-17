import json,pathlib,collections,datetime,hashlib
root=pathlib.Path(r'releases\PowerAutomateMCP\PAD_KnowledgeBase\04_actions')
kb=root.parent
catalog=json.loads((kb/'03_actions'/'ACTION_CATALOG.json').read_text(encoding='utf-8-sig'))['actions']
cat_ids={a['pad_automation_id'] for a in catalog}
entries=[]
for p in sorted((root/'records').rglob('*.json')):
 obj=json.loads(p.read_text(encoding='utf-8-sig'))
 if 'pad_automation_id' not in obj: raise ValueError('Missing ID '+str(p))
 entries.append((obj,p))
ids=[o['pad_automation_id'] for o,_ in entries]
if len(entries)!=619 or len(set(ids))!=619 or set(ids)!=cat_ids: raise ValueError('Record/catalog coverage mismatch')
by_id={o['pad_automation_id']:(o,p) for o,p in entries}
ordered=[]
for a in sorted(catalog,key=lambda x:(x['category_name'].casefold(),x['display_name'].casefold(),x['pad_automation_id'])):
 o,p=by_id[a['pad_automation_id']]
 item=dict(o)
 item['source_record_json']=p.relative_to(root).as_posix()
 md=p.with_suffix('.md')
 item['source_record_markdown']=md.relative_to(root).as_posix() if md.exists() else None
 ordered.append(item)
statuses=dict(sorted(collections.Counter(o['verification_status'] for o in ordered).items()))
categories=dict(sorted(collections.Counter(o['category_name'] for o in ordered).items()))
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
collection={'schema_version':'1.0','collection_id':'pad.phase04.all_actions','title':'PAD Action Knowledge Base - Unified Collection','generated_at':now,'scope':'619 actions observed in Phase 03 UIA catalog; not a universal PAD inventory','record_count':len(ordered),'unique_action_count':len(set(ids)),'verification_status_counts':statuses,'category_counts':categories,'configuration_complete':False,'notes':['All original action records and evidence remain unchanged.','Partially documented means dialog opened/cancelled, not full field validation.','Catalog-only means configuration uninspected; blocked means inspection issue.','No action execution is implied by inclusion in this collection.'],'actions':ordered}
out=root/'PAD_ACTIONS_UNIFIED_COLLECTION.json'
out.write_text(json.dumps(collection,ensure_ascii=False,indent=2),encoding='utf-8')
md=['# PAD Actions - Unified Collection','',f'Generated: {now}','',f'**{len(ordered)} unique actions / {len(cat_ids)} catalog actions** across **{len(categories)} categories**.','', 'This is one consolidated reference; original records and evidence are retained. Configuration verification is incomplete.','','## Verification status','']
md.extend(f'- \`{key}\`: {count}' for key,count in statuses.items())
md+=['','## Categories','']
for category,count in categories.items(): md.append(f'- {category}: {count}')
md+=['','## Action index','', '| Category | Action | Status | Automation ID |','|---|---|---|---|']
for a in ordered:
 esc=lambda x:str(x).replace('|','\\|').replace('\n',' ')
 md.append('| '+ ' | '.join(map(esc,[a['category_name'],a['display_name'],a['verification_status'],a['pad_automation_id']]))+' |')
md+=['','## Source and audit','', '- Individual JSON/Markdown: `records/`','- Canonical Phase 03 catalog: `../03_actions/ACTION_CATALOG.json`','- Coverage audit: `archive/batch_evidence/PHASE_04_RECORD_COVERAGE_AUDIT.json`','- Unified JSON: `PAD_ACTIONS_UNIFIED_COLLECTION.json`','', '**Do not treat catalog-only records as verified action configurations.**']
(root/'PAD_ACTIONS_UNIFIED_COLLECTION.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
parsed=json.loads(out.read_text(encoding='utf-8'))
assert len(parsed['actions'])==619 and len({a['pad_automation_id'] for a in parsed['actions']})==619
audit={'generated_at':now,'unified_json':out.name,'unified_markdown':'PAD_ACTIONS_UNIFIED_COLLECTION.md','source_records':619,'unified_actions':619,'unique_ids':619,'missing_from_catalog':[],'extra_from_catalog':[],'status_counts':statuses,'category_count':len(categories),'json_bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'original_records_modified':False}
(root/'PAD_ACTIONS_UNIFIED_COLLECTION_AUDIT.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
print(json.dumps(audit,indent=2))

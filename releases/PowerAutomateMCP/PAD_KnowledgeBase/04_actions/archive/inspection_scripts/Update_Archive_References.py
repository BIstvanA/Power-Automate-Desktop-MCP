import json,pathlib,re,collections
root=pathlib.Path(r'releases\PowerAutomateMCP\PAD_KnowledgeBase\04_actions')
mapping=json.loads((root/'archive/ARCHIVE_PATH_MAP.json').read_text(encoding='utf-8-sig'))
counts=collections.Counter()
targets=list((root/'records').rglob('*.json'))+list((root/'records').rglob('*.md'))+[root/'PHASE_04_CHECKPOINT.json',root/'PHASE_04_CHECKPOINT.md']
for p in targets:
 text=p.read_text(encoding='utf-8-sig')
 old=text
 for name,new in mapping.items():
  text=text.replace('04_actions/'+name,'04_actions/'+new)
  text=text.replace('04_actions\\'+name,'04_actions\\'+new.replace('/','\\'))
  text=re.sub(r'(?<![A-Za-z0-9_./\\])'+re.escape(name)+r'(?![A-Za-z0-9_.])',lambda m:new,text)
 if text!=old:
  p.write_text(text,encoding='utf-8')
  counts['record' if 'records' in p.parts else 'checkpoint']+=1
builder=root/'Build_Unified_Collection.py'
text=builder.read_text(encoding='utf-8')
text=text.replace('PHASE_04_RECORD_COVERAGE_AUDIT.json','archive/batch_evidence/PHASE_04_RECORD_COVERAGE_AUDIT.json')
builder.write_text(text,encoding='utf-8')
print(dict(counts))

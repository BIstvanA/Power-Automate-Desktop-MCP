$ErrorActionPreference='Stop'
$k='releases\PowerAutomateMCP\PAD_KnowledgeBase'
$ids=@('ActiveDirectory.CreateGroup','ActiveDirectory.CreateObject','ActiveDirectory.CreateUser','ActiveDirectory.GetGroupInfo','ActiveDirectory.ModifyUser','ActiveDirectory.MoveObject','ActiveDirectory.RenameObject','ActiveDirectory.UpdateUserInfo')
$changed=@()
foreach($f in @(Get-ChildItem (Join-Path $k '04_actions/records') -Recurse -Filter '*.json')){
 $r=Get-Content $f.FullName -Raw|ConvertFrom-Json
 if($r.pad_automation_id -notin $ids){continue}
 if($r.verification_status -ne 'blocked'){throw ('Unexpected status '+$f.FullName)}
 $old=@($r.evidence)
 $r.verification_status='catalog_documented_configuration_uninspected'
 $r.evidence=@('03_actions/ACTION_CATALOG.json','04_actions/EVIDENCE_MISMATCH_CORRECTION_8.json')
 $r.dialog_opened=$false
 $r.dialog_cancelled=$false
 $r.dialog_title=$null
 $r|Add-Member -NotePropertyName evidence_correction -NotePropertyValue ([pscustomobject]@{reason='No matching action result found in any phase04 batch evidence file; earlier batch reference was assigned incorrectly';previous_evidence=$old;configuration_inspected=$false;corrected_at_utc=[DateTime]::UtcNow.ToString('o')}) -Force
 $r.limitations=@('Catalog discovery verified; no action-specific configuration inspection evidence exists','Do not infer fields, defaults, requiredness, dependencies or runtime behavior','No action saved or executed')
 $r|ConvertTo-Json -Depth 25|Set-Content $f.FullName -Encoding UTF8
 $md=[IO.Path]::ChangeExtension($f.FullName,'.md')
 if(!(Test-Path $md)){throw ('Missing markdown '+$md)}
 $content=@('# '+$r.display_name,'','**Status:** catalog_documented_configuration_uninspected','','**Catalog description:** '+$r.catalog_description,'','## Evidence and limits','','- Catalog entry: '+$r.pad_automation_id,'- Verified source: 03_actions/ACTION_CATALOG.json','- No matching action-specific inspection result exists in the Phase 04 batch evidence files.','- Earlier cited batch evidence was incorrect and has been removed.','- Configuration dialog, fields, defaults, requiredness, dependencies and behavior remain unverified.','- No action saved or executed.','','## Correction audit','','04_actions/EVIDENCE_MISMATCH_CORRECTION_8.json')
 $content|Set-Content $md -Encoding UTF8
 $changed+=([pscustomobject]@{id=$r.pad_automation_id;record=$f.FullName;previous_evidence=$old;status=$r.verification_status})
}
if($changed.Count -ne 8){throw ('Expected 8 records, found '+$changed.Count)}
$audit=[ordered]@{corrected_at_utc=[DateTime]::UtcNow.ToString('o');reason='Eight records had evidence citations with no matching automation_id in any phase04 batch evidence';method='Reconciled all phase04 batch evidence files by exact automation_id';changes=$changed;flow_execution='none';sandbox_changes='none'}
$audit|ConvertTo-Json -Depth 10|Set-Content (Join-Path $k '04_actions/EVIDENCE_MISMATCH_CORRECTION_8.json') -Encoding UTF8
$records=@(Get-ChildItem (Join-Path $k '04_actions/records') -Recurse -Filter '*.json'|ForEach-Object {Get-Content $_.FullName -Raw|ConvertFrom-Json})
$x=Get-Content (Join-Path $k '04_actions/PHASE_04_CHECKPOINT.json') -Raw|ConvertFrom-Json
$x.record_status_counts=@($records|Group-Object verification_status|Select-Object Name,Count)
$x.updated_at=[DateTime]::UtcNow.ToString('o')
$x|Add-Member -NotePropertyName evidence_mismatch_correction -NotePropertyValue ([pscustomobject]@{count=8;audit='04_actions/EVIDENCE_MISMATCH_CORRECTION_8.json';note='Reclassified 8 uninspected actions from blocked to catalog-only; no dialog evidence'}) -Force
$x|ConvertTo-Json -Depth 25|Set-Content (Join-Path $k '04_actions/PHASE_04_CHECKPOINT.json') -Encoding UTF8
$summary=@('# Phase 04 - Checkpoint','','Status: paused after Batch 089; sandbox was verified empty at last live recheck.','',('Records: '+$records.Count+'/619'),'','Status counts:')+@($x.record_status_counts|ForEach-Object {'- '+$_.Name+': '+$_.Count})+@('','Eight Active Directory evidence mismatches corrected; these are catalog-only, not inspected.','Audit: 04_actions/EVIDENCE_MISMATCH_CORRECTION_8.json','', 'Next planned batch: 090 after safety review.')
$summary|Set-Content (Join-Path $k '04_actions/PHASE_04_CHECKPOINT.md') -Encoding UTF8
[pscustomobject]@{changed=$changed.Count;counts=$x.record_status_counts}|ConvertTo-Json -Depth 5
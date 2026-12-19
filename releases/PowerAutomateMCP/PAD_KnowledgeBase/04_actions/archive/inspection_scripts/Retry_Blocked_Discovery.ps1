$ErrorActionPreference='Stop'
$k='releases\PowerAutomateMCP\PAD_KnowledgeBase'
$records=@(Get-ChildItem (Join-Path $k '04_actions/records') -Recurse -Filter '*.json'|ForEach-Object {Get-Content $_.FullName -Raw|ConvertFrom-Json})
$targets=@($records|Where-Object {$_.verification_status -eq 'blocked' -and $_.category_name -in @('Excel','UI automation','Active Directory')}|Sort-Object category_name,pad_automation_id)
$jobs=@()
foreach($cat in @('Excel','UI automation','Active Directory')){
 $items=@($targets|Where-Object {$_.category_name -eq $cat}|Select-Object -ExpandProperty pad_automation_id)
 for($i=0;$i -lt $items.Count;$i+=3){
  $jobs+=([pscustomobject]@{batch=(111+$jobs.Count).ToString('000');category=$cat;ids=@($items|Select-Object -Skip $i -First 3)})
 }
}
$log=@()
foreach($j in $jobs){
 $n=$j.batch
 if(Test-Path (Join-Path $k ('04_actions/BATCH_'+$n+'_CHECKPOINT.json'))){continue}
 try{
  $null=& (Join-Path $k '04_actions/Inspect_Phase04_Batch.ps1') -Category $j.category -Batch $n -ActionIds ([string[]]$j.ids) 2>&1
  $e=Get-Content (Join-Path $k ('04_actions/phase04_batch'+$n+'_evidence.json')) -Raw|ConvertFrom-Json
  $null=python -B (Join-Path $k '04_actions/Build_Phase04_Generic.py') $n 2>&1
  $log+=([pscustomobject]@{batch=$n;category=$j.category;inspected=@($e.results|Where-Object {$_.status -eq 'dialog_inspected' -and $_.cancelled}).Count;blocked=@($e.results|Where-Object {$_.status -ne 'dialog_inspected' -or !$_.cancelled}).Count;rows=$e.sandbox_rows_after;builder_exit=$LASTEXITCODE})
  if($e.sandbox_rows_after -ne 0 -or $LASTEXITCODE -ne 0){break}
 }catch{$log+=([pscustomobject]@{batch=$n;error=$_.Exception.Message});break}
}
$log|ConvertTo-Json -Depth 6
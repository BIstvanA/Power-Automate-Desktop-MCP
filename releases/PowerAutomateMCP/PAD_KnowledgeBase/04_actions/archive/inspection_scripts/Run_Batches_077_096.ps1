$ErrorActionPreference='Stop'
$k='releases\PowerAutomateMCP\PAD_KnowledgeBase'
$a=Get-Content (Join-Path $k '03_actions/ACTION_CATALOG.json') -Raw|ConvertFrom-Json
$r=@(Get-ChildItem (Join-Path $k '04_actions/records') -Recurse -Filter '*.json'|ForEach-Object {Get-Content $_.FullName -Raw|ConvertFrom-Json})
$ids=@($r|Select-Object -ExpandProperty pad_automation_id)
$cats=@('Active Directory','Terminal emulation','Workstation','IBM cognitive','Microsoft cognitive','Google cognitive','AI Builder (Preview)','Work queues','Microsoft Copilot Studio')
$skip=@('Workstation.ShowDesktop','LanguageConstructs.LogOffUser','Workstation.EmptyRecycleBin','LanguageConstructs.ShutdownComputer','Workstation.LockWorkstation','Workstation.ControlScreenSaver','TerminalEmulation.CloseSession')
$jobs=@()
foreach($cat in $cats){
 $items=@($a.actions|Where-Object {$_.category_name -eq $cat -and $_.pad_automation_id -notin $ids -and $_.pad_automation_id -notin $skip})
 for($i=0;$i -lt $items.Count;$i+=3){
  $part=@($items|Select-Object -Skip $i -First 3|Select-Object -ExpandProperty pad_automation_id)
  if($jobs.Count -lt 20){$jobs+=([pscustomobject]@{batch=(77+$jobs.Count).ToString('000');category=$cat;ids=$part})}
 }
}
$log=@()
foreach($job in $jobs){
 $n=$job.batch
 if(Test-Path (Join-Path $k ('04_actions/BATCH_'+$n+'_CHECKPOINT.json'))){continue}
 try{
  $null=& (Join-Path $k '04_actions/Inspect_Phase04_Batch.ps1') -Category $job.category -Batch $n -ActionIds ([string[]]$job.ids) 2>&1
  $ev=Get-Content (Join-Path $k ('04_actions/phase04_batch'+$n+'_evidence.json')) -Raw|ConvertFrom-Json
  $null=python -B (Join-Path $k '04_actions/Build_Phase04_Generic.py') $n 2>&1
  $code=$LASTEXITCODE
  $log+=([pscustomobject]@{batch=$n;category=$job.category;records=@($ev.results).Count;blocked=@($ev.results|Where-Object {$_.status -ne 'dialog_inspected'}|ForEach-Object {$_.id});rows=$ev.sandbox_rows_after;builder_exit=$code})
  if($ev.sandbox_rows_after -ne 0 -or $code -ne 0){break}
 }catch{$log+=([pscustomobject]@{batch=$n;error=$_.Exception.Message});break}
}
$log|ConvertTo-Json -Depth 6

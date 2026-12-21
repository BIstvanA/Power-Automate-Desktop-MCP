$ErrorActionPreference='Stop'
$k='releases\PowerAutomateMCP\PAD_KnowledgeBase'
$a=Get-Content (Join-Path $k '03_actions/ACTION_CATALOG.json') -Raw|ConvertFrom-Json
$r=@(Get-ChildItem (Join-Path $k '04_actions/records') -Recurse -Filter '*.json'|ForEach-Object {Get-Content $_.FullName -Raw|ConvertFrom-Json})
$ids=@($r|Select-Object -ExpandProperty pad_automation_id)
$skip=@('Cmd.Close','TerminalEmulation.CloseSession','Workstation.ShowDesktop','Workstation.EmptyRecycleBin','Workstation.LockWorkstation','Workstation.ControlScreenSaver','LanguageConstructs.LogOffUser','LanguageConstructs.ShutdownComputer')
$jobs=@()
foreach($cat in @('Browser automation','Excel','UI automation','SAP automation','IBM cognitive','Microsoft cognitive','Google cognitive','Azure','AWS','Microsoft Teams')){
 $items=@($a.actions|Where-Object {$_.category_name -eq $cat -and $_.pad_automation_id -notin $ids -and $_.pad_automation_id -notin $skip})
 for($i=0;$i -lt $items.Count;$i+=3){
  if($jobs.Count -ge 30){break}
  $jobs+=([pscustomobject]@{batch=(124+$jobs.Count).ToString('000');category=$cat;ids=@($items|Select-Object -Skip $i -First 3|Select-Object -ExpandProperty pad_automation_id)})
 }
 if($jobs.Count -ge 30){break}
}
if($jobs.Count -ne 30){throw ('Only '+$jobs.Count+' jobs')}
$manifest=Join-Path $k '04_actions/BATCHES_124_153_MANIFEST.json'
$jobs|ConvertTo-Json -Depth 6|Set-Content $manifest -Encoding UTF8
$log=@()
foreach($j in $jobs){
 $n=$j.batch
 $cp=Join-Path $k ('04_actions/BATCH_'+$n+'_CHECKPOINT.json')
 if(Test-Path $cp){$log+=([pscustomobject]@{batch=$n;status='already_completed'});continue}
 try{
  $null=& (Join-Path $k '04_actions/Inspect_Phase04_Batch.ps1') -Category $j.category -Batch $n -ActionIds ([string[]]$j.ids) 2>&1
  $e=Get-Content (Join-Path $k ('04_actions/phase04_batch'+$n+'_evidence.json')) -Raw|ConvertFrom-Json
  if($e.sandbox_rows_after -ne 0){$log+=([pscustomobject]@{batch=$n;status='STOP_SANDBOX_NONEMPTY';rows=$e.sandbox_rows_after});break}
  $null=python -B (Join-Path $k '04_actions/Build_Phase04_Generic.py') $n 2>&1
  $code=$LASTEXITCODE
  $log+=([pscustomobject]@{batch=$n;category=$j.category;results=@($e.results).Count;inspected=@($e.results|Where-Object {$_.status -eq 'dialog_inspected' -and $_.cancelled}).Count;blocked=@($e.results|Where-Object {$_.status -ne 'dialog_inspected' -or !$_.cancelled}).Count;rows=$e.sandbox_rows_after;builder_exit=$code})
  if($code -ne 0){break}
  if(@($e.results|Where-Object {$_.reason -like '*Cancel control*'}).Count -gt 0){break}
 }catch{$log+=([pscustomobject]@{batch=$n;status='STOP_ERROR';error=$_.Exception.Message});break}
}
$log|ConvertTo-Json -Depth 6|Set-Content (Join-Path $k '04_actions/BATCHES_124_153_RUN_LOG.json') -Encoding UTF8
$log|ConvertTo-Json -Depth 6
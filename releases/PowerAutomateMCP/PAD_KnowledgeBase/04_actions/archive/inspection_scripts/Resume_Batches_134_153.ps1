$ErrorActionPreference='Stop'
$k='releases\PowerAutomateMCP\PAD_KnowledgeBase'
$all=Get-Content (Join-Path $k '04_actions/BATCHES_124_153_MANIFEST.json') -Raw|ConvertFrom-Json
$jobs=@($all|Where-Object {[int]$_.batch -ge 134})
$log=@()
foreach($j in $jobs){
 $n=$j.batch
 if(Test-Path (Join-Path $k ('04_actions/BATCH_'+$n+'_CHECKPOINT.json'))){$log+=([pscustomobject]@{batch=$n;status='already_completed'});continue}
 try{
  $null=& (Join-Path $k '04_actions/Inspect_Phase04_Batch.ps1') -Category $j.category -Batch $n -ActionIds ([string[]]$j.ids) 2>&1
  $e=Get-Content (Join-Path $k ('04_actions/phase04_batch'+$n+'_evidence.json')) -Raw|ConvertFrom-Json
  if($e.sandbox_rows_after -ne 0){$log+=([pscustomobject]@{batch=$n;status='STOP_SANDBOX_NONEMPTY';rows=$e.sandbox_rows_after});break}
  $null=python -B (Join-Path $k '04_actions/Build_Phase04_Generic.py') $n 2>&1
  $code=$LASTEXITCODE
  $log+=([pscustomobject]@{batch=$n;category=$j.category;results=@($e.results).Count;inspected=@($e.results|Where-Object {$_.status -eq 'dialog_inspected' -and $_.cancelled}).Count;blocked=@($e.results|Where-Object {$_.status -ne 'dialog_inspected' -or !$_.cancelled}).Count;rows=$e.sandbox_rows_after;builder_exit=$code})
  if($code -ne 0 -or @($e.results|Where-Object {$_.reason -like '*Cancel control*'}).Count -gt 0){break}
 }catch{$log+=([pscustomobject]@{batch=$n;status='STOP_ERROR';error=$_.Exception.Message});break}
}
$log|ConvertTo-Json -Depth 6|Set-Content (Join-Path $k '04_actions/BATCHES_134_153_RUN_LOG.json') -Encoding UTF8
$log|ConvertTo-Json -Depth 6
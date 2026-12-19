$ErrorActionPreference='Stop'
$k='releases\PowerAutomateMCP\PAD_KnowledgeBase'
$jobs=ConvertFrom-Json @'
[["028","Message boxes",["Display.ShowMessageDialog","Display.SelectFromListDialog","Display.SelectDateDialog"]],["029","Message boxes",["Display.SelectFolder","Display.SelectFileDialog","Display.InputDialog"]],["030","Scripting",["Scripting.RunDotNetScript","Scripting.RunDOSCommand","Scripting.RunVBScript"]],["031","Scripting",["Scripting.RunJavascript","Scripting.RunPythonScript","Scripting.RunPowershellScript"]],["032","Cryptography",["Cryptography.HashFromFileWithKey","Cryptography.HashTextWithKey","Cryptography.EncryptFromFile","Cryptography.HashFromFile"]],["033","Cryptography",["Cryptography.HashText","Cryptography.EncryptText","Cryptography.DecryptText","Cryptography.DecryptToFile"]],["034","Database",["Database.Close","Database.ExecuteSqlStatement","Database.Connect"]],["035","HTTP",["Web.InvokeSoapService","Web.DownloadFromWeb","Web.InvokeWebService"]],["036","Email",["Email.RetrieveEmails","Email.ProcessEmails","Email.SendEmail"]],["037","Windows services",["Services.Stop","Wait.Services.WaitForService","Services.Pause"]],["038","Windows services",["Services.Resume","If.Services.IfService","Services.Start"]],["039","PowerPoint",["PowerPoint.SavePowerPoint","PowerPoint.WriteToPowerPoint","PowerPoint.LaunchPowerPoint"]],["040","PowerPoint",["PowerPoint.MovePowerPointSlide","PowerPoint.ClosePowerPoint","PowerPoint.AttachToRunningPowerPoint"]]]
'@
$log=@()
foreach($job in $jobs){
 $n=[string]$job[0];$cat=[string]$job[1];$ids=[string[]]$job[2]
 try {
  $result=& (Join-Path $k '04_actions/Inspect_Phase04_Batch.ps1') -Category $cat -Batch $n -ActionIds $ids 2>&1
  $ev=Get-Content (Join-Path $k ('04_actions/phase04_batch'+$n+'_evidence.json')) -Raw|ConvertFrom-Json
  $build=python -B (Join-Path $k '04_actions/Build_Phase04_Generic.py') $n 2>&1
  $bad=@($ev.results|Where-Object {$_.status -ne 'dialog_inspected' -or !$_.cancelled})
  $log+=([pscustomobject]@{batch=$n;category=$cat;records=@($ev.results).Count;blocked=@($bad|Select-Object -ExpandProperty automation_id);sandbox_rows=$ev.sandbox_rows_after;build_exit=$LASTEXITCODE})
  if($ev.sandbox_rows_after -ne 0 -or $LASTEXITCODE -ne 0){break}
 }catch{$log+=([pscustomobject]@{batch=$n;error=$_.Exception.Message});break}
}
$log|ConvertTo-Json -Depth 6
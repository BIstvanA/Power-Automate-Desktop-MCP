$ErrorActionPreference='Stop'
$k='releases\PowerAutomateMCP\PAD_KnowledgeBase'
$jobs=ConvertFrom-Json @'
[["047","PowerPoint",["PowerPoint.WriteToPowerPoint","PowerPoint.LaunchPowerPoint","PowerPoint.DeletePowerPointSlide"]],["048","PowerPoint",["PowerPoint.ReadFromPowerPoint","PowerPoint.AddPowerPointSlide","PowerPoint.CopyPastePowerPointSlide"]],["049","Word",["Word.LaunchWord","Word.WriteToWord","Word.SaveWord","Word.CloseWord"]],["050","Word",["Word.InsertImageToWord","Word.FindAndReplaceWord","Word.Attach","Word.ReadFromWord"]],["051","System",["System.RunApplication","If.System.IfProcess","System.GetEnvironmentVariable","System.DeleteEnvironmentVariable"]],["052","System",["System.TerminateProcess","System.Ping","Wait.System.WaitForProcess","System.SetEnvironmentVariable"]],["053","Outlook",["Outlook.SaveOutlookEmailMessages","Outlook.Close","Outlook.ProcessEmailMessages","Outlook.SendEmailThroughOutlook"]],["054","Outlook",["Outlook.Launch","Outlook.RespondToMailMessage","Outlook.RetrieveEmailMessages"]],["055","Access",["Access.CloseAccess","Access.RunAccessMacro","Access.ReadAccessTable"]],["056","Access",["Access.RunAccessQuery","Access.LaunchAccess"]],["057","CMD session",["Cmd.Close","Cmd.WaitForText","Cmd.ReadFromCmdSession"]],["058","CMD session",["Cmd.Write","Cmd.Open"]],["059","OCR",["OCR.ExtractTextWithOCR","If.OCR.IfTextOnScreen","Wait.OCR.WaitForTextOnScreen"]],["060","Testing",["LanguageConstructs.RunTestFlow","LanguageConstructs.RunTestSubFlow","Testing.Assert"]],["061","PGP Cryptography",["PGP.PgpDecryptFile","PGP.PgpEncryptFile"]],["062","Database",["Database.ExecuteSqlStatement","Database.Connect"]],["063","Cryptography",["Cryptography.EncryptText","Cryptography.DecryptText","Cryptography.DecryptToFile"]],["064","Exchange Server",["Exchange.SendMessage","Exchange.ConnectToExchangeServer","Exchange.ProcessExchangeMessages","Exchange.RetrieveExchangeMessages"]],["065","Message boxes",["Display.ShowCustomDialog"]],["066","HTTP",["Web.InvokeWebService"]]]
'@
$log=@()
foreach($job in $jobs){
 if([int]$job[0] -lt 57){continue}
 $n=[string]$job[0];$cat=[string]$job[1];$ids=[string[]]$job[2]
 try {
  $result=& (Join-Path $k '04_actions/Inspect_Phase04_Batch.ps1') -Category $cat -Batch $n -ActionIds $ids 2>&1
  $ev=Get-Content (Join-Path $k ('04_actions/phase04_batch'+$n+'_evidence.json')) -Raw|ConvertFrom-Json
  $build=python -B (Join-Path $k '04_actions/Build_Phase04_Generic.py') $n 2>&1
  $code=$LASTEXITCODE
  $bad=@($ev.results|Where-Object {$_.status -ne 'dialog_inspected' -or !$_.cancelled})
  $log+=([pscustomobject]@{batch=$n;category=$cat;records=@($ev.results).Count;blocked=@($bad|Select-Object -ExpandProperty automation_id);sandbox_rows=$ev.sandbox_rows_after;build_exit=$code})
  if($ev.sandbox_rows_after -ne 0 -or $code -ne 0){break}
 }catch{$log+=([pscustomobject]@{batch=$n;error=$_.Exception.Message});break}
}
$log|ConvertTo-Json -Depth 6

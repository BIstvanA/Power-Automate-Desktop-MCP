$ErrorActionPreference='Stop'
$k='releases\PowerAutomateMCP\PAD_KnowledgeBase'
$jobs=ConvertFrom-Json @'
[["057","CMD session",["Cmd.WaitForText","Cmd.ReadFromCmdSession"]],["058","CMD session",["Cmd.Write","Cmd.Open"]],["059","OCR",["OCR.ExtractTextWithOCR","If.OCR.IfTextOnScreen","Wait.OCR.WaitForTextOnScreen"]],["060","Testing",["LanguageConstructs.RunTestFlow","LanguageConstructs.RunTestSubFlow","Testing.Assert"]],["061","PGP Cryptography",["PGP.PgpDecryptFile","PGP.PgpEncryptFile"]],["062","Database",["Database.ExecuteSqlStatement","Database.Connect"]],["063","Cryptography",["Cryptography.EncryptText","Cryptography.DecryptText","Cryptography.DecryptToFile"]],["064","Exchange Server",["Exchange.SendMessage","Exchange.ConnectToExchangeServer","Exchange.ProcessExchangeMessages","Exchange.RetrieveExchangeMessages"]],["065","Message boxes",["Display.ShowCustomDialog"]],["066","HTTP",["Web.InvokeWebService"]],["067","Logging",["Logging.LogMessage"]],["068","Mouse and keyboard",["MouseAndKeyboard.MoveMouseToImage","MouseAndKeyboard.MoveMouseToTextOnScreenWithOCR","Wait.MouseAndKeyboard.WaitForMouse"]],["069","Mouse and keyboard",["MouseAndKeyboard.PressReleaseKey","MouseAndKeyboard.GetKeyboardLayout","MouseAndKeyboard.SetKeyState"]],["070","Mouse and keyboard",["MouseAndKeyboard.MoveMouse","MouseAndKeyboard.WaitForShortcutKey","MouseAndKeyboard.SendMouseClick"]],["071","Mouse and keyboard",["MouseAndKeyboard.SetKeyboardLayout","MouseAndKeyboard.BlockInput","MouseAndKeyboard.GetMousePosition","MouseAndKeyboard.SendKeys"]],["072","FTP",["FTP.InvokeCommand","FTP.DownloadFiles","FTP.ChangeWorkingDirectory"]],["073","FTP",["FTP.DeleteFiles","FTP.CreateDirectory","FTP.OpenConnection"]],["074","FTP",["FTP.UploadFolders","FTP.ListDirectory","FTP.UploadFiles"]],["075","FTP",["FTP.DeleteDirectory","FTP.OpenSecureConnection","FTP.RenameFile"]],["076","FTP",["FTP.DownloadFolders","FTP.CloseConnection","FTP.SynchronizeDirectory"]]]
'@
$log=@()
foreach($job in $jobs){
 $n=[string]$job[0];$cat=[string]$job[1];$ids=[string[]]$job[2]
 if(Test-Path (Join-Path $k ('04_actions/BATCH_'+$n+'_CHECKPOINT.json'))){continue}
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
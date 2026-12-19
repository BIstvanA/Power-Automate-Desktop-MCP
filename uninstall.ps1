param([switch]$ConfirmRemoveVenv)
if (!$ConfirmRemoveVenv) { Write-Output 'Only removes the project virtual environment; pass -ConfirmRemoveVenv to proceed.'; exit }
$p = Join-Path $PSScriptRoot '.venv'
if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Recurse -Force }

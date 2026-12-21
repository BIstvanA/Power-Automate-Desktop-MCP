$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (!(Test-Path $python)) { throw 'Run install.ps1 first' }
& $python (Join-Path $PSScriptRoot 'server.py')
exit $LASTEXITCODE

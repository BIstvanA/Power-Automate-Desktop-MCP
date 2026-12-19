$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$py = Get-Command python -ErrorAction Stop
& $py.Source -c "import sys; assert sys.version_info >= (3,11)"
if ($LASTEXITCODE -ne 0) { throw 'Python 3.11+ required' }
$venvDir = Join-Path $PSScriptRoot '.venv'
# Windows virtual environments contain machine- and location-specific paths.
# Rebuild the project-owned environment so this also repairs a copied venv.
& $py.Source -m venv --clear $venvDir
if ($LASTEXITCODE -ne 0) { throw 'venv creation failed' }
$venv = Join-Path $venvDir 'Scripts\python.exe'
& $venv -m pip install -r requirements-dev.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
if (!(Test-Path config/local.json)) { Copy-Item config/default.json config/local.json }
& $venv -c "import json; from pad_mcp.detection import installed; print(json.dumps(installed(),indent=2))"
if ($LASTEXITCODE -ne 0) { throw 'PAD detection failed' }
$pythonToml = ConvertTo-Json -InputObject ($venv.Replace('\','/')) -Compress
$serverToml = ConvertTo-Json -InputObject ((Join-Path $PSScriptRoot 'server.py').Replace('\','/')) -Compress
$toml = @(
'[mcp_servers.power_automate_mcp]'
('command = ' + $pythonToml)
('args = [' + $serverToml + ']')
'startup_timeout_sec = 30'
'tool_timeout_sec = 90'
) -join [Environment]::NewLine
$codexDir = Join-Path $PSScriptRoot '.codex'
New-Item -ItemType Directory -Path $codexDir -Force | Out-Null
# This file is generated from this checkout's current location on every install.
[IO.File]::WriteAllText((Join-Path $codexDir 'config.toml'), $toml, [Text.UTF8Encoding]::new($false))
& $venv -m pytest -q
if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }

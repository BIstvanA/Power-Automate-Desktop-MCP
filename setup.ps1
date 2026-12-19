param(
    [ValidateSet('Source', 'Portable')]
    [string]$Mode = 'Source',
    [switch]$BuildPortable,
    [switch]$SkipTests
)

$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

function Find-Python {
    foreach ($candidate in @('py', 'python')) {
        $command = Get-Command $candidate -ErrorAction SilentlyContinue
        if (!$command) { continue }
        if ($candidate -eq 'py') {
            & $command.Source -3.11 -c 'import sys; assert sys.version_info >= (3,11)' 2>$null
        } else {
            & $command.Source -c 'import sys; assert sys.version_info >= (3,11)' 2>$null
        }
        if ($LASTEXITCODE -eq 0) { return @{ Source = $command.Source; Launcher = $candidate } }
    }
    return $null
}

function Invoke-Python([string]$Python, [string[]]$Arguments) {
    & $Python @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Python command failed: $($Arguments -join ' ')" }
}

if ($Mode -eq 'Portable') {
    $portableSetup = Join-Path $PSScriptRoot 'releases\PowerAutomateMCP\setup-portable.ps1'
    if (!(Test-Path -LiteralPath $portableSetup)) { throw "Portable release setup script not found: $portableSetup" }
    & $portableSetup
    if ($LASTEXITCODE -and $LASTEXITCODE -ne 0) { throw 'Portable setup failed.' }
    Write-Host 'Portable MCP registration is ready. Open releases\PowerAutomateMCP in Codex and trust it if prompted.'
    return
}

$python = Find-Python
if (!$python) {
    $winget = Get-Command winget -ErrorAction SilentlyContinue
    if (!$winget) { throw 'Python 3.11+ is required. Install Python from https://www.python.org/downloads/windows/ (enable the Python launcher), then rerun setup.ps1.' }
    Write-Host 'Installing Python 3.12 using Windows Package Manager...'
    & $winget.Source install --id Python.Python.3.12 --exact --scope user --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) { throw 'Python installation failed. Install Python 3.11+ and rerun setup.ps1.' }
    $python = Find-Python
    if (!$python) { throw 'Python was installed but is not available in this PowerShell session. Close and reopen PowerShell, then rerun setup.ps1.' }
}

$venvDir = Join-Path $PSScriptRoot '.venv'
$venvPython = Join-Path $venvDir 'Scripts\python.exe'
if (!(Test-Path -LiteralPath $venvPython)) {
    if ($python.Launcher -eq 'py') { Invoke-Python $python.Source @('-3.11', '-m', 'venv', $venvDir) }
    else { Invoke-Python $python.Source @('-m', 'venv', $venvDir) }
}
Invoke-Python $venvPython @('-m', 'pip', 'install', '--upgrade', 'pip')
Invoke-Python $venvPython @('-m', 'pip', 'install', '-r', 'requirements-dev.txt')

$localConfig = Join-Path $PSScriptRoot 'config\local.json'
$defaultConfig = Join-Path $PSScriptRoot 'config\default.json'
if (!(Test-Path -LiteralPath $localConfig)) { Copy-Item -LiteralPath $defaultConfig -Destination $localConfig }

$pythonToml = ConvertTo-Json -InputObject ($venvPython.Replace('\','/')) -Compress
$serverToml = ConvertTo-Json -InputObject ((Join-Path $PSScriptRoot 'server.py').Replace('\','/')) -Compress
$toml = @('[mcp_servers.power_automate_mcp]'; ('command = ' + $pythonToml); ('args = [' + $serverToml + ']'); 'startup_timeout_sec = 30'; 'tool_timeout_sec = 90') -join [Environment]::NewLine
$codexDir = Join-Path $PSScriptRoot '.codex'
New-Item -ItemType Directory -Path $codexDir -Force | Out-Null
[IO.File]::WriteAllText((Join-Path $codexDir 'config.toml'), $toml, [Text.UTF8Encoding]::new($false))

$vsCodeConfigPath = Join-Path $PSScriptRoot '.mcp.json'
$vsCodeConfig = @{
    mcpServers = @{
        powerAutomateMcp = @{
            type = 'stdio'
            command = $venvPython.Replace('\','/')
            args = @((Join-Path $PSScriptRoot 'server.py').Replace('\','/'))
        }
    }
} | ConvertTo-Json -Depth 6
[IO.File]::WriteAllText($vsCodeConfigPath, $vsCodeConfig + [Environment]::NewLine, [Text.UTF8Encoding]::new($false))

Write-Host 'Checking for Power Automate Desktop...'
Invoke-Python $venvPython @('-c', 'import json; from pad_mcp.detection import installed; print(json.dumps(installed(), indent=2))')
if (!$SkipTests) { Invoke-Python $venvPython @('-m', 'pytest', '-q') }

if ($BuildPortable) {
    Write-Host 'Building a separate portable package under portable\...'
    & (Join-Path $PSScriptRoot 'build-portable.ps1')
    if ($LASTEXITCODE -ne 0) { throw 'Portable build failed.' }
    Write-Host 'Portable package built. To register it instead of source mode, run: .\setup.ps1 -Mode Portable'
}

Write-Host ''
Write-Host 'Source setup is complete.'
Write-Host 'Open this repository folder in VS Code. In Copilot Chat, select the Copilot agent and approve powerAutomateMcp when prompted.'
Write-Host 'Open this repository folder in Codex and trust it if prompted, then restart Codex.'
Write-Host 'Safe defaults remain in effect: UI writes, execution, screenshots and catalog persistence are disabled.'

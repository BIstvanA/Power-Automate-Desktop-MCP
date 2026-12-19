$ErrorActionPreference = 'Stop'
$exe = Join-Path $PSScriptRoot 'PowerAutomateMCP.exe'
if (!(Test-Path -LiteralPath $exe)) {
    $exe = Join-Path $PSScriptRoot 'portable\PowerAutomateMCP\PowerAutomateMCP.exe'
}
if (!(Test-Path -LiteralPath $exe)) { throw 'Build or copy portable\PowerAutomateMCP first, or run this script inside the package folder.' }

$exeToml = ConvertTo-Json -InputObject $exe.Replace('\','/') -Compress
$toml = @(
    '[mcp_servers.power_automate_mcp]'
    ('command = ' + $exeToml)
    'args = []'
    'startup_timeout_sec = 30'
    'tool_timeout_sec = 90'
) -join [Environment]::NewLine
$codexDir = Join-Path $PSScriptRoot '.codex'
New-Item -ItemType Directory -Path $codexDir -Force | Out-Null
[IO.File]::WriteAllText((Join-Path $codexDir 'config.toml'), $toml, [Text.UTF8Encoding]::new($false))
Write-Output 'Portable Codex MCP config created for this folder.'
Write-Output 'Open this folder in Codex and trust it if prompted.'

[CmdletBinding()]
param(
    [string]$ZipPath = "",
    [string]$RepositoryUrl = "https://github.com/BIstvanA/Power-Automate-Desktop-MCP.git"
)

$ErrorActionPreference = 'Stop'

function Invoke-Robocopy {
    param([string]$Source, [string]$Destination, [switch]$ExcludeGit)
    $roboArgs = @($Source, $Destination, '/E', '/COPY:DAT', '/DCOPY:DAT', '/R:2', '/W:2', '/NP')
    if ($ExcludeGit) { $roboArgs += @('/XD', '.git') }
    & robocopy.exe @roboArgs | Out-Host
    $code = $LASTEXITCODE
    if ($code -ge 8) { throw "Robocopy failed ($code): $Source -> $Destination" }
}

if ([string]::IsNullOrWhiteSpace($ZipPath)) {
    $candidates = @(
        (Join-Path $PSScriptRoot 'PADmcpGithub.zip'),
        (Join-Path $HOME 'Downloads\PADmcpGithub.zip'),
        (Join-Path $HOME 'Desktop\PADmcpGithub.zip')
    )
    $ZipPath = $candidates | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
}
if ([string]::IsNullOrWhiteSpace($ZipPath)) {
    $ZipPath = Read-Host 'Enter the full path to PADmcpGithub.zip'
}
if (!(Test-Path -LiteralPath $ZipPath -PathType Leaf)) { throw "ZIP not found: $ZipPath" }
$ZipPath = (Resolve-Path -LiteralPath $ZipPath).Path
if (!(Get-Command git.exe -ErrorAction SilentlyContinue)) { throw 'Git for Windows is required. Install it and sign in with Git Credential Manager.' }
if (!(Get-Command robocopy.exe -ErrorAction SilentlyContinue)) { throw 'Robocopy is required (included with Windows).' }

Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive = [System.IO.Compression.ZipFile]::OpenRead($ZipPath)
try {
    $entries = @($archive.Entries)
    $fileEntries = @($entries | Where-Object { !$_.FullName.EndsWith('/') })
    if ($fileEntries.Count -eq 0) { throw 'The ZIP contains no files.' }
    $bad = @($fileEntries | Where-Object {
        $_.FullName.StartsWith('/') -or $_.FullName -match '(^|[/\\])\.\.([/\\]|$)'
    })
    if ($bad.Count) { throw 'The ZIP contains an unsafe absolute or parent-relative path.' }
    if (@($fileEntries | Where-Object { !$_.FullName.StartsWith('PADmcpGithub/') }).Count) {
        throw 'Unexpected ZIP layout: expected all files under PADmcpGithub/.'
    }
    $tooLarge = @($fileEntries | Where-Object { $_.Length -ge 100MB })
    if ($tooLarge.Count) {
        $names = ($tooLarge | ForEach-Object { "$($_.FullName) ($($_.Length) bytes)" }) -join '; '
        throw "GitHub blocks regular Git files at 100 MB. Oversized files: $names"
    }
    $expectedFiles = $fileEntries.Count
    $expectedBytes = ($fileEntries | Measure-Object -Property Length -Sum).Sum
} finally {
    $archive.Dispose()
}

$workRoot = Join-Path $env:SystemDrive ("PADmcp-" + [guid]::NewGuid().ToString('N').Substring(0,8))
$extractRoot = Join-Path $workRoot 'extract'
$repoPath = Join-Path $workRoot 'repo'
New-Item -ItemType Directory -Path $extractRoot -Force | Out-Null
Write-Host "ZIP validated: $expectedFiles files, $([math]::Round($expectedBytes / 1MB, 1)) MiB uncompressed." -ForegroundColor Cyan
Write-Host 'Cloning the public repository. Git Credential Manager may open a sign-in window.' -ForegroundColor Cyan
& git.exe clone --branch main $RepositoryUrl $repoPath
if ($LASTEXITCODE -ne 0) { throw 'git clone failed. Sign in to GitHub with Git Credential Manager and rerun.' }
& git.exe -C $repoPath config core.longpaths true
if ($LASTEXITCODE -ne 0) { throw 'Could not enable Git long-path support.' }

Write-Host 'Extracting the source archive...' -ForegroundColor Cyan
Expand-Archive -LiteralPath $ZipPath -DestinationPath $extractRoot -Force
$projectRoot = Join-Path $extractRoot 'PADmcpGithub'
if (!(Test-Path -LiteralPath $projectRoot -PathType Container)) { throw 'PADmcpGithub folder was not found after extraction.' }

Write-Host 'Copying all archive files, including build output, the Python environment and releases...' -ForegroundColor Cyan
Invoke-Robocopy -Source $projectRoot -Destination $repoPath -ExcludeGit

# A .git directory cannot live inside another Git working tree as a normal directory.
# Preserve every original Git metadata file under a safe archival name instead.
$originalGit = Join-Path $projectRoot '.git'
if (Test-Path -LiteralPath $originalGit -PathType Container) {
    $metadataPath = Join-Path $repoPath 'source-git-metadata'
    Invoke-Robocopy -Source $originalGit -Destination $metadataPath
}

# Verify every file from the ZIP exists at its destination with the same byte length.
# The original .git/ paths are preserved under source-git-metadata/.
$sourceFiles = @(Get-ChildItem -LiteralPath $projectRoot -File -Recurse -Force)
$missing = New-Object System.Collections.Generic.List[string]
foreach ($file in $sourceFiles) {
    $relative = $file.FullName.Substring($projectRoot.Length).TrimStart('\', '/')
    if ($relative -match '^(?i)\.git([/\\])') {
        $relative = $relative -replace '^(?i)\.git([/\\])', 'source-git-metadata/'
    }
    $relative = $relative.Replace('/', '\')
    $destination = Join-Path $repoPath $relative
    if (!(Test-Path -LiteralPath $destination -PathType Leaf)) {
        $missing.Add($relative)
        continue
    }
    $copied = Get-Item -LiteralPath $destination
    if ($copied.Length -ne $file.Length) { $missing.Add("$relative (size mismatch)"); continue }
    $sourceHash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash
    $destinationHash = (Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash
    if ($sourceHash -ne $destinationHash) { $missing.Add("$relative (SHA-256 mismatch)") }
}
if ($missing.Count) {
    $sample = ($missing | Select-Object -First 20) -join [Environment]::NewLine
    throw "File verification failed for $($missing.Count) entries: $sample Working files retained at $workRoot"
}

# Force-add every archive path: the ZIP's .gitignore excludes build/, .build-venv/ and *.pyc.
Write-Host 'Staging every imported file (including paths ignored by .gitignore)...' -ForegroundColor Cyan
& git.exe -C $repoPath add --force --all
if ($LASTEXITCODE -ne 0) { throw "git add failed. Working copy retained at $repoPath" }
$tracked = @(& git.exe -C $repoPath ls-files)
if ($tracked.Count -lt $expectedFiles) {
    throw "Only $($tracked.Count) files are tracked; expected at least $expectedFiles. Working copy retained at $repoPath"
}

& git.exe -C $repoPath status --short
Write-Host "Verified $($sourceFiles.Count) source-archive files by byte length and SHA-256; $($tracked.Count) Git paths are tracked." -ForegroundColor Green
Write-Host 'Creating the complete-import commit...' -ForegroundColor Cyan
& git.exe -C $repoPath -c core.quotepath=false commit -m 'Import complete PADmcpGithub archive'
if ($LASTEXITCODE -ne 0) { throw "git commit failed. Working copy retained at $repoPath" }

Write-Host 'Pushing the complete import to main...' -ForegroundColor Cyan
& git.exe -C $repoPath push origin main
if ($LASTEXITCODE -ne 0) {
    throw ('Push failed. Files and commit are retained at {0}. Resolve GitHub authentication or remote conflicts, then run: git -C "{0}" push origin main' -f $repoPath)
}

$commit = (& git.exe -C $repoPath rev-parse HEAD).Trim()
Write-Host ''
Write-Host 'FULL ARCHIVE IMPORT PUSHED SUCCESSFULLY' -ForegroundColor Green
Write-Host "Repository: $RepositoryUrl"
Write-Host "Commit: $commit"
Write-Host "Original ZIP files copied: $expectedFiles"
Write-Host "Tracked Git paths: $($tracked.Count)"
Write-Host 'The original .git history is preserved in source-git-metadata/; it was renamed so it cannot overwrite the new repository metadata.'
Write-Host "Working copy retained at: $repoPath"

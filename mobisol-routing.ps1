$ErrorActionPreference = 'Stop'
$root = 'C:\onedrive1\OneDrive - HELL ENERGY SRL\Power BI\BI Reports'
$server = Join-Path $root 'Aktivitas riport\2026\Mobisol server download'
$monthly = Join-Path $server 'monthly download'
$vitrine = Join-Path $root 'Vitrine\2024\Reparatii\Mobisol'
$weekly = Join-Path $root 'Aktivitas riport\2026\Activitate Saptamanala 2026'
$log = Join-Path $server 'mobisol-routing.log'
$lockPath = Join-Path $server 'mobisol-routing.lock'
# Windows PowerShell 5.1 can read this script without a Unicode BOM.
$vitrineMarker = 'H' + [char]0x0171 + 't' + [char]0x0151
$weeklyMarker = 'K' + [char]0x00e9 + 'pvisel' + [char]0x0151

function Write-RoutingLog($stage, $source, $destination, $result) {
    $record = [ordered]@{
        time = [DateTime]::UtcNow.ToString('o')
        stage = $stage
        filename = [IO.Path]::GetFileName($source)
        source = $source
        destination = $destination
        result = $result
    }
    Add-Content -LiteralPath $log -Encoding UTF8 -Value ($record | ConvertTo-Json -Compress)
}

function Get-EligibleFiles($folder) {
    Get-ChildItem -LiteralPath $folder -File | Where-Object {
        $_.Name -notmatch '^(~\$|~)|\.(tmp|temp|partial|part|crdownload|download)$' -and
        $_.FullName -ne $log -and $_.FullName -ne $lockPath
    }
}

function Wait-StableFile($path, $expectedLength = $null) {
    $timer = [Diagnostics.Stopwatch]::StartNew()
    $previous = $null
    do {
        $file = Get-Item -LiteralPath $path -ErrorAction SilentlyContinue
        if ($file -and !$file.PSIsContainer -and
            ($null -eq $expectedLength -or $file.Length -eq $expectedLength)) {
            $sample = "$($file.Length):$($file.LastWriteTimeUtc.Ticks)"
            if ($sample -eq $previous) { return $file }
            $previous = $sample
        } else {
            $previous = $null
        }
        Start-Sleep -Seconds 2
    } while ($timer.Elapsed.TotalSeconds -lt 60)
    throw 'File readiness timed out.'
}

foreach ($directory in @($monthly, $server, $vitrine, $weekly)) {
    if (!(Test-Path -LiteralPath $directory -PathType Container)) {
        throw "Required folder is unavailable: $directory"
    }
}

try {
    $runLock = [IO.File]::Open($lockPath, 'OpenOrCreate', 'ReadWrite', 'None')
} catch [IO.IOException] {
    if (($_.Exception.HResult -band 0xffff) -ne 32) { throw }
    Write-Output 'Another Mobisol routing run holds the lock.'
    exit 0
}

try {
    $sources = @(Get-EligibleFiles $monthly)
    if ($sources.Count -eq 0) { exit 0 }

    $copies = @{}
    $failures = 0
    foreach ($source in $sources) {
        $prefix = ($source.BaseName -split '\.', 2)[0]
        $target = Join-Path $server ($prefix + '.xlsx')
        if (!$prefix -or (Test-Path -LiteralPath $target)) {
            Write-RoutingLog 'copy' $source.FullName $target 'collision or empty normalized name; source retained'
            continue
        }
        $temporary = Join-Path $server ([Guid]::NewGuid().ToString() + '.partial')
        try {
            $original = Wait-StableFile $source.FullName
            [IO.File]::Copy($source.FullName, $temporary, $false)
            $null = Wait-StableFile $temporary $original.Length
            $current = Get-Item -LiteralPath $source.FullName
            if ($current.LastWriteTimeUtc -ne $original.LastWriteTimeUtc -or $current.Length -ne $original.Length) {
                throw 'Source changed during copy.'
            }
            [IO.File]::Move($temporary, $target)
            $copies[$target] = $source.FullName
            Write-RoutingLog 'copy' $source.FullName $target 'copied and verified'
        } catch {
            $failures++
            Write-RoutingLog 'copy' $source.FullName $target 'failed; source retained'
        } finally {
            if (Test-Path -LiteralPath $temporary -PathType Leaf) {
                [IO.File]::Delete($temporary)
            }
        }
    }

    foreach ($file in @(Get-EligibleFiles $server)) {
        $target = $file.FullName
        $classification = 'unrouted'
        if ($file.BaseName.Contains($vitrineMarker)) {
            $target = Join-Path $vitrine $file.Name
            $classification = 'vitrine'
        } elseif ($file.BaseName.Contains($weeklyMarker)) {
            $target = Join-Path $weekly $file.Name
            $classification = 'weekly'
        }
        try {
            if ($target -ne $file.FullName -and (Test-Path -LiteralPath $target)) {
                Write-RoutingLog $classification $file.FullName $target 'collision; server file and source retained'
                continue
            }
            $stable = Wait-StableFile $file.FullName
            if ($target -ne $file.FullName) {
                [IO.File]::Move($file.FullName, $target)
                $null = Wait-StableFile $target $stable.Length
            }
            Write-RoutingLog $classification $file.FullName $target 'verified'
            if ($copies.ContainsKey($file.FullName)) {
                Write-RoutingLog 'cleanup' $copies[$file.FullName] $target 'dry run; would delete source'
            }
        } catch {
            $failures++
            Write-RoutingLog $classification $file.FullName $target 'failed; monthly source retained'
        }
    }
    if ($failures -gt 0) { throw "$failures file operations failed. See the routing log." }
} finally {
    $runLock.Dispose()
}

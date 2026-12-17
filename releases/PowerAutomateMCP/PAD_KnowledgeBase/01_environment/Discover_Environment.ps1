param([switch]$NoWrite)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$now=[DateTime]::UtcNow.ToString('o')
$limitations=@()
$processes=@(Get-Process | Where-Object {$_.ProcessName -match '^(PAD\.|Microsoft\.Flow\.RPA\.)'} | ForEach-Object { [ordered]@{name=$_.ProcessName;pid=$_.Id;path=$_.Path;version=$_.FileVersion;has_main_window=($_.MainWindowHandle -ne 0)} })
$installs=@(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*','HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*','HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*' -ErrorAction SilentlyContinue | Where-Object {$_.DisplayName -match 'Power Automate'} | Select-Object DisplayName,DisplayVersion,InstallLocation,Publisher)
$appx=@();try {$appx=@(Get-AppxPackage '*PowerAutomate*' | Select-Object Name,Version,InstallLocation)}catch{$limitations+='Appx enumeration unavailable'}
$versions=@($processes | Where-Object {$_.name -in @('PAD.Console.Host','PAD.Designer') -and $_.version} | ForEach-Object {$_.version} | Sort-Object -Unique)
$version=$null;if($versions.Count -eq 1){$version=$versions[0]}else{$limitations+='Running console/designer version missing or ambiguous; do not assume installed package is active'}
$windows=@();$screens=@()
try {
Add-Type -AssemblyName System.Windows.Forms
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class PadEnvNative {
 public delegate bool Callback(IntPtr h, IntPtr p);
 [DllImport("user32.dll")] public static extern bool EnumWindows(Callback cb, IntPtr p);
 [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h,out uint pid);
 [DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern IntPtr MonitorFromPoint(POINT p,uint flags);
 [DllImport("shcore.dll")] public static extern int GetDpiForMonitor(IntPtr h,int type,out uint x,out uint y);
 [StructLayout(LayoutKind.Sequential)] public struct POINT {public int X;public int Y;}
}
'@
$ids=@($processes|ForEach-Object {$_.pid})
$list=New-Object System.Collections.Generic.List[object]
$cb=[PadEnvNative+Callback]{param($h,$unused) $owner=0;[void][PadEnvNative]::GetWindowThreadProcessId($h,[ref]$owner);if($owner -in $ids -and [PadEnvNative]::IsWindowVisible($h)){ $d=$null;try{$d=[PadEnvNative]::GetDpiForWindow($h)}catch{};$list.Add(@{pid=$owner;handle=$h.ToInt64();dpi=$d})};return $true}
[void][PadEnvNative]::EnumWindows($cb,[IntPtr]::Zero);$windows=@($list.ToArray())
$screens=@([System.Windows.Forms.Screen]::AllScreens|ForEach-Object {$s=$_;$pt=New-Object PadEnvNative+POINT;$pt.X=$s.Bounds.X+1;$pt.Y=$s.Bounds.Y+1;$x=[uint32]0;$y=[uint32]0;$d=$null;try{$m=[PadEnvNative]::MonitorFromPoint($pt,2);if([PadEnvNative]::GetDpiForMonitor($m,0,[ref]$x,[ref]$y) -eq 0){$d=$x}}catch{};@{device=$s.DeviceName;primary=$s.Primary;bounds=@{x=$s.Bounds.X;y=$s.Bounds.Y;width=$s.Bounds.Width;height=$s.Bounds.Height};reported_dpi=$d}})
}catch{$limitations+='Native window or monitor inspection failed: '+$_.Exception.GetType().Name}
$limitations+=@('Monitor DPI and bounds may be virtualized by caller DPI awareness','PAD UI language not verified; Windows UI culture is only a hint','Licensing, permissions, browser extension readiness and action execution not tested','Runtime IDs and paths are ephemeral; refresh before use')
$profile=[ordered]@{schema_version='1.0';observed_at=$now;source='Local read-only Windows discovery';pad_version=$version;version_candidates=$versions;installations=$installs;appx=$appx;processes=$processes;windows=$windows;displays=$screens;culture=(Get-Culture).Name;windows_ui_culture=(Get-UICulture).Name;pad_ui_language=$null;limitations=$limitations}
$profiles=Join-Path $PSScriptRoot 'versions';$match=$false;if($version){$match=Test-Path (Join-Path $profiles ($version+'\version_profile.json'))}
$profile.compatibility=if($match){'exact_version_candidate_requires_locale_and_task_checks'}elseif($version){'unknown_version'}else{'unknown_active_version'}
$cap=[ordered]@{observed_at=$now;pad_version=$version;status='partially_verified';components=@($processes|Group-Object name|ForEach-Object {@{name=$_.Name;count=$_.Count;status='component_observed'}});operational_capabilities='not_tested'}
if(!$NoWrite){$runtime=Join-Path $PSScriptRoot 'runtime';New-Item -ItemType Directory -Force $runtime|Out-Null;$profile|ConvertTo-Json -Depth 20|Set-Content (Join-Path $runtime 'current_environment.json') -Encoding UTF8;$cap|ConvertTo-Json -Depth 20|Set-Content (Join-Path $runtime 'current_capabilities.json') -Encoding UTF8}
$profile|ConvertTo-Json -Depth 20

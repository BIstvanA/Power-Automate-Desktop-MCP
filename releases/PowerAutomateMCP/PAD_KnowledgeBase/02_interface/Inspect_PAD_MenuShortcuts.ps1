param([string[]]$Menus=@('File','Edit','Debug','Tools','View','Help'))
$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$root=[System.Windows.Automation.AutomationElement]::RootElement
$p=Get-Process PAD.Designer|Where-Object {$_.MainWindowHandle -ne 0}|Select-Object -First 1
if(!$p){throw 'Visible PAD Designer not found'}
$win=@($root.FindAll([System.Windows.Automation.TreeScope]::Children,[System.Windows.Automation.Condition]::TrueCondition)|Where-Object {$_.Current.ProcessId -eq $p.Id})[0]
$menuCond=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty,[System.Windows.Automation.ControlType]::MenuItem)
$records=New-Object System.Collections.Generic.List[object]
foreach($target in $Menus){
 $matches=@($win.FindAll([System.Windows.Automation.TreeScope]::Subtree,$menuCond)|Where-Object {$_.Current.Name -eq $target})
 $tops=@($matches|Where-Object {$_.Current.IsEnabled -and -not $_.Current.IsOffscreen -and @($_.GetSupportedPatterns()|ForEach-Object {$_.ProgrammaticName}) -contains 'ExpandCollapsePatternIdentifiers.Pattern'})
 if($tops.Count -ne 1){$records.Add(@{menu=$target;status='unresolved';matches=$tops.Count});continue}
 $item=$tops[0]
 try{$exp=$item.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern);$exp.Expand();Start-Sleep -Milliseconds 350
 $entries=@($win.FindAll([System.Windows.Automation.TreeScope]::Subtree,$menuCond)|Where-Object {$_.Current.IsEnabled -or !$_.Current.IsOffscreen}|ForEach-Object {
  $name=$_.Current.Name
  if($name.Length -gt 85 -or $name -match '[\\/@]'){$name='[redacted]'}
  [ordered]@{name=$name;automation_id=$_.Current.AutomationId;accelerator_key=$_.Current.AcceleratorKey;access_key=$_.Current.AccessKey;enabled=$_.Current.IsEnabled}
 })
 $records.Add([ordered]@{menu=$target;status='observed';items=$entries})
 $exp.Collapse()
 }catch{$records.Add(@{menu=$target;status='blocked';error_type=$_.Exception.GetType().Name})}
}
$now=[DateTime]::UtcNow.ToString('o')
$e=@{observed_at=$now;source='UIAutomation MenuItem ControlType and AcceleratorKey/AccessKey';pad_version=$p.FileVersion;status='inspected';records=$records.ToArray();limitations=@('Menu accelerator key may be blank even when a shortcut exists','No keyboard shortcuts executed','Menu labels observed in current English interface')}
$folder=Join-Path (Split-Path -Parent $PSScriptRoot) '10_evidence\ui_trees'
$e|ConvertTo-Json -Depth 20|Set-Content (Join-Path $folder 'phase_02_shortcuts_menus.json') -Encoding UTF8
$e|ConvertTo-Json -Depth 15
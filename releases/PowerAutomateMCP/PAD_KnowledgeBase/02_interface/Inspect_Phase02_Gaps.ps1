param([switch]$NoWrite)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$kb=Split-Path -Parent $PSScriptRoot
$now=[DateTime]::UtcNow.ToString('o')
$desktop=[System.Windows.Automation.AutomationElement]::RootElement
$version=$null
$versionCandidates=@(Get-Process PAD.Console.Host,PAD.Designer -ErrorAction SilentlyContinue|Where-Object {$_.FileVersion}|ForEach-Object {$_.FileVersion}|Sort-Object -Unique)
if($versionCandidates.Count -eq 1){$version=$versionCandidates[0]}
$winCond=[System.Windows.Automation.Condition]::TrueCondition
$tops=$desktop.FindAll([System.Windows.Automation.TreeScope]::Children,$winCond)
$designerProc=@(Get-Process PAD.Designer -ErrorAction SilentlyContinue|Where-Object {$_.MainWindowHandle -ne 0}|Select-Object -First 1)
$consoleProc=@(Get-Process PAD.Console.Host -ErrorAction SilentlyContinue|Select-Object -First 1)
$observations=New-Object System.Collections.Generic.List[object]
function Find-One($window,[string]$id) {
 $condition=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::AutomationIdProperty,$id)
 $found=$window.FindAll([System.Windows.Automation.TreeScope]::Subtree,$condition)
 if($found.Count -ne 1){throw "UIA ID not unique or absent: $id; count $($found.Count)"}
 return $found[0]
}
function Filter-MenuText([string]$s) {
 if(!$s){return $null}
 if($s.Length -gt 85 -or $s -match '(\\|/|@|[A-Za-z]:|https?:|[0-9a-f]{8}-[0-9a-f]{4})'){return '[redacted]'}
 return $s
}
if($designerProc.Count -eq 1) {
 $designerProcessId=$designerProc[0].Id
 $win=@($tops|Where-Object {$_.Current.ProcessId -eq $designerProcessId -and $_.Current.AutomationId -eq 'DesignerMainWindow'}|Select-Object -First 1)
 if($win.Count -eq 1){
  $items=@(
   @{pane='Variables';owner='VariablesSidePanelItem';button='VariablesContextButton'},
   @{pane='UI elements';owner='ControlsRepoSidePanelItem';button='ContextButton'},
   @{pane='Images';owner='ImagesRepoSidePanelItem';button='ImagesContextButton'}
  )
  foreach($spec in $items){
   try {
    $own=Find-One $win[0] $spec.owner
    $sel=$own.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern)
    $sel.Select()
    Start-Sleep -Milliseconds 180
    $trigger=Find-One $win[0] $spec.button
    $trigger.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke()
    Start-Sleep -Milliseconds 250
    $menus=@($win[0].FindAll([System.Windows.Automation.TreeScope]::Subtree,[System.Windows.Automation.Condition]::TrueCondition)|Where-Object {$_.Current.ControlType -eq [System.Windows.Automation.ControlType]::Menu -and $_.Current.ClassName -eq 'ContextMenu'})
    $list=New-Object System.Collections.Generic.List[object]
    foreach($menu in $menus){
     $condition=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty,[System.Windows.Automation.ControlType]::MenuItem)
     foreach($el in $menu.FindAll([System.Windows.Automation.TreeScope]::Descendants,$condition)) {
      $c=$el.Current
      $list.Add([ordered]@{name=(Filter-MenuText $c.Name);automation_id=if($c.AutomationId -and $c.AutomationId.Length -lt 100){$c.AutomationId}else{$null};control_type=$c.ControlType.ProgrammaticName;enabled=$c.IsEnabled})
     }
    }
    $observations.Add([ordered]@{area=$spec.pane;status='inspected';menu_count=$menus.Count;items=@($list.ToArray());trigger_automation_id=$spec.button;action_taken='opened_context_menu_only'})
    # Selecting the panel itself dismisses its context popup without executing a menu item.
    try{$sel.Select()}catch{}
   }catch {
    $observations.Add([ordered]@{area=$spec.pane;status='partial';reason=$_.Exception.GetType().Name;action_taken='inspection_attempt_only'})
   }
  }
 }
}
$settings=[ordered]@{area='Console Settings';status='unresolved';probe='UIAutomation descendant tree before and after toggling SettingsToggleButton';reason='No settings-specific subtree or top-level PAD window appeared in prior comparison; not assumed to be absent in app';interaction='Toggle was restored Off';requires_further_method='Alternative accessibility/browser-hosted inspection or user-visible screenshot with privacy review'}
if($consoleProc.Count -eq 1){
 $cw=@($tops|Where-Object {$_.Current.ProcessId -eq $consoleProc[0].Id -and $_.Current.AutomationId -eq 'ConsoleMainWindow'}|Select-Object -First 1)
 if($cw.Count -eq 1){$settings.probe='Console window present. Previous focused UIA descendant diff returned zero new IDs after Settings toggle.'}
}
$observations.Add($settings)
$result=[ordered]@{schema_version='1.0';observed_at=$now;observed_version=$version;version_is_execution_requirement=$false;source='Local UIAutomation menu inspection';records=@($observations.ToArray());limitations=@('Menu names redacted if path-like or personal','No menu command executed','Settings content remains unresolved','No production flows or settings modified')}
if(!$NoWrite){$dir=Join-Path $PSScriptRoot 'gap_inspections';New-Item -ItemType Directory -Force $dir|Out-Null;$result|ConvertTo-Json -Depth 15|Set-Content (Join-Path $dir 'context_and_settings.json') -Encoding UTF8}
$result|ConvertTo-Json -Depth 15

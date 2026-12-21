param([string[]]$ActionIds=@('Variables.CreateNewList','Variables.SortList','Variables.ShuffleList','Variables.GenerateRandomNumber','Variables.MergeLists'))
$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public class PadKBMouse {
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int X,int Y);
 [DllImport("user32.dll")] public static extern void mouse_event(uint dwFlags,uint dx,uint dy,uint cButtons,uint dwExtraInfo);
 public static void DoubleClick(int x,int y) { SetCursorPos(x,y); System.Threading.Thread.Sleep(120); mouse_event(2,0,0,0,0);mouse_event(4,0,0,0,0);System.Threading.Thread.Sleep(90);mouse_event(2,0,0,0,0);mouse_event(4,0,0,0,0); }
}
'@
$root=[System.Windows.Automation.AutomationElement]::RootElement
$wins=@($root.FindAll('Children',[System.Windows.Automation.Condition]::TrueCondition)|Where-Object {$_.Current.AutomationId -eq 'DesignerMainWindow' -and $_.Current.Name -match 'PAD_KB_TEST_SANDBOX'})
if($wins.Count -ne 1){throw 'Isolated sandbox designer window not uniquely found'}
$win=$wins[0]
function FindId($parent,$id){
 $c=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::AutomationIdProperty,$id)
 return $parent.FindFirst('Descendants',$c)
}
$tab=FindId $win 'ActionsSidePanelItem'
if($tab){try{$tab.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Select()}catch{}}
$tree=FindId $win 'ActionsTreeView'
if(!$tree){throw 'Actions tree missing'}
try{$scroll=$tree.GetCurrentPattern([System.Windows.Automation.ScrollPattern]::Pattern);if($scroll.Current.VerticallyScrollable){$scroll.SetScrollPercent([System.Windows.Automation.ScrollPattern]::NoScroll,0);Start-Sleep -Milliseconds 250}}catch{}
$cat=FindId $tree 'Variables'
if(!$cat){throw 'Variables category missing'}
$expand=$cat.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern)
$was=$expand.Current.ExpandCollapseState.ToString()
if($was -eq 'Collapsed'){$expand.Expand();Start-Sleep -Milliseconds 250}
$results=@()
foreach($id in $ActionIds){
 $row=[ordered]@{automation_id=$id;status='blocked';reason=$null;observed_at=[DateTime]::UtcNow.ToString('o');dialog=$null;cancelled=$false}
 try{
  $item=FindId $tree $id
  if(!$item){$row.reason='Action not instantiated in tree';$results+= $row;continue}
  try{$item.GetCurrentPattern([System.Windows.Automation.ScrollItemPattern]::Pattern).ScrollIntoView()}catch{}
  Start-Sleep -Milliseconds 150
  $bounds=$item.Current.BoundingRectangle
  if($item.Current.IsOffscreen -or $bounds.Width -lt 4 -or $bounds.Height -lt 4){$row.reason='Action item offscreen or invalid bounds';$results+=$row;continue}
  [PadKBMouse]::DoubleClick([int]($bounds.Left+$bounds.Width/2),[int]($bounds.Top+$bounds.Height/2))
  Start-Sleep -Milliseconds 450
  $dialogs=@($win.FindAll('Descendants',(New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty,[System.Windows.Automation.ControlType]::Window)))|Where-Object {$_.Current.AutomationId -eq 'DialogWindow'})
  if(!$dialogs.Count){$row.reason='No configuration dialog detected; possible UI nonresponse';$results+=$row;continue}
  $dialog=$dialogs[0]
  $elements=@($dialog.FindAll('Descendants',[System.Windows.Automation.Condition]::TrueCondition)|ForEach-Object {
   $e=$_
   [ordered]@{id=$e.Current.AutomationId;name=$e.Current.Name;role=$e.Current.ControlType.ProgrammaticName;help=$e.Current.HelpText;enabled=$e.Current.IsEnabled;patterns=@($e.GetSupportedPatterns()|ForEach-Object {$_.ProgrammaticName})}
  })
  $row.dialog=[ordered]@{name=$dialog.Current.Name;id=$dialog.Current.AutomationId;elements=$elements}
  $row.status='dialog_inspected'
  $cancel=@($dialog.FindAll('Descendants',(New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty,[System.Windows.Automation.ControlType]::Button)))|Where-Object {$_.Current.AutomationId -match 'Cancel' -or $_.Current.Name -eq 'Cancel'})
  if($cancel.Count -eq 1){$cancel[0].GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke();$row.cancelled=$true}
  else{$row.reason='Cancel control not uniquely identified';$results+=$row;break}
  Start-Sleep -Milliseconds 220
 }catch{$row.reason=$_.Exception.Message}
 $results+=$row
 if(!$row.cancelled){break}
}
if($was -eq 'Collapsed'){try{$expand.Collapse()}catch{}}
$out=[ordered]@{schema_version='1.0';sandbox_window='PAD_KB_TEST_SANDBOX';observed_at=[DateTime]::UtcNow.ToString('o');version_is_execution_requirement=$false;action_execution='none';results=$results}
$out|ConvertTo-Json -Depth 20|Set-Content (Join-Path $PSScriptRoot 'phase04_batch001_evidence.json') -Encoding UTF8
[pscustomobject]@{results=@($results|ForEach-Object {@{id=$_.automation_id;status=$_.status;cancelled=$_.cancelled;reason=$_.reason;controls=if($_.dialog){@($_.dialog.elements).Count}else{0}}})}|ConvertTo-Json -Depth 8
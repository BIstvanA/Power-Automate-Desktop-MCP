$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$root=[System.Windows.Automation.AutomationElement]::RootElement
$w=@($root.FindAll('Children',[System.Windows.Automation.Condition]::TrueCondition)|Where-Object {$_.Current.AutomationId -eq 'DesignerMainWindow'})
if($w.Count -ne 1){throw 'Designer absent or ambiguous'}
$version=(Get-Process -Id $w[0].Current.ProcessId).FileVersion
$c=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::AutomationIdProperty,'ActionsTreeView')
$t=$w[0].FindFirst('Descendants',$c)
$q=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty,[System.Windows.Automation.ControlType]::TreeItem)
$walker=[System.Windows.Automation.TreeWalker]::ControlViewWalker
function Children($e){foreach($n in $e.FindAll('Descendants',$q)){$p=$walker.GetParent($n);while($p -and $p.Current.ControlType -ne [System.Windows.Automation.ControlType]::TreeItem -and !$p.Equals($e)){$p=$walker.GetParent($p)};if($p -and $p.Equals($e)){$n}}}
$records=New-Object System.Collections.Generic.List[object]
$errors=New-Object System.Collections.Generic.List[string]
function Visit($e,$path,$names){
 $id=$e.Current.AutomationId;$name=$e.Current.Name
 $p=$e.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern)
 $state=$p.Current.ExpandCollapseState.ToString()
 $kind=if($state -eq 'LeafNode'){'action'}else{'category'}
 $next=@($path)+@($id);$labels=@($names)+@($name)
 $records.Add([ordered]@{ui_id=$id;name=$name;path=$next;labels=$labels;kind=$kind;description=$e.Current.HelpText;enabled=$e.Current.IsEnabled;initial_state=$state})
 if($kind -eq 'category'){
 try{if($state -eq 'Collapsed'){$p.Expand();Start-Sleep -Milliseconds 120}
 $kids=@(Children $e);if(!$kids.Count){$errors.Add('Empty expanded category: '+($next -join '/'))}
 foreach($k in $kids){Visit $k $next $labels}
 }catch{$errors.Add(($next -join '/')+': '+$_.Exception.Message)}
 finally{if($state -eq 'Collapsed'){try{$p.Collapse()}catch{}}}
 }
}
$top=@($t.FindAll('Descendants',$q)|Where-Object {$n=$_;$p=$walker.GetParent($n);$nested=$false;while($p -and !$p.Equals($t)){if($p.Current.ControlType -eq [System.Windows.Automation.ControlType]::TreeItem){$nested=$true;break};$p=$walker.GetParent($p)};!$nested})
foreach($e in $top){try{Visit $e @() @()}catch{$errors.Add($_.Exception.Message)}}
$out=[ordered]@{observed_version=$version;observed_at=[DateTime]::UtcNow.ToString('o');top_count=$top.Count;records=@($records.ToArray());errors=@($errors.ToArray());method='UIA recursive expansion and parent-scoped tree enumeration'}
$out|ConvertTo-Json -Depth 15|Set-Content (Join-Path $PSScriptRoot 'phase03_observations.json') -Encoding UTF8
[pscustomobject]@{top=$top.Count;records=$records.Count;actions=@($records|Where-Object kind -eq action).Count;errors=@($errors.ToArray())}|ConvertTo-Json -Depth 5

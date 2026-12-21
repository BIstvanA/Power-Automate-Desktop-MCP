param(
 [switch]$PersistEvidence
)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$root=[System.Windows.Automation.AutomationElement]::RootElement
$wins=@($root.FindAll([System.Windows.Automation.TreeScope]::Children,[System.Windows.Automation.Condition]::TrueCondition)|
 Where-Object {$_.Current.AutomationId -eq 'DesignerMainWindow' -and $_.Current.ControlType -eq [System.Windows.Automation.ControlType]::Window})
if($wins.Count -ne 1){throw "Designer window not unique: $($wins.Count)"}
$window=$wins[0]
$version=(Get-Process -Id $window.Current.ProcessId).FileVersion
$treeCond=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::AutomationIdProperty,'ActionsTreeView')
$tree=$window.FindFirst([System.Windows.Automation.TreeScope]::Descendants,$treeCond)
if(!$tree){throw 'ActionsTreeView missing'}
$itemCond=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty,[System.Windows.Automation.ControlType]::TreeItem)
$walker=[System.Windows.Automation.TreeWalker]::ControlViewWalker
$visited=New-Object System.Collections.Generic.List[object]
$errors=New-Object System.Collections.Generic.List[string]
function Find-Direct($parent) {
 $arr=New-Object System.Collections.Generic.List[object]
 foreach($el in $parent.FindAll([System.Windows.Automation.TreeScope]::Descendants,$itemCond)){
  $p=$walker.GetParent($el)
  $nested=$false
  while($p -and !$p.Equals($parent)){
   if($p.Current.ControlType -eq [System.Windows.Automation.ControlType]::TreeItem){$nested=$true;break}
   $p=$walker.GetParent($p)
  }
  if(!$nested -and $p -and $p.Equals($parent)){$arr.Add($el)}
 }
 return @($arr.ToArray())
}
function Walk-Category($category,[string[]]$path){
 $aid=$category.Current.AutomationId
 $name=$category.Current.Name
 $current=@($path)+@($aid)
 $p=$category.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern)
 $initial=$p.Current.ExpandCollapseState.ToString()
 if($initial -eq 'LeafNode'){
  $visited.Add([ordered]@{kind='action';ui_id=$aid;path=$current;name=$name;description=$category.Current.HelpText;enabled=$category.Current.IsEnabled})
  return
 }
 try{
  if($initial -ne 'Expanded'){$p.Expand();Start-Sleep -Milliseconds 90}
  $first=@(Find-Direct $category)
  $initialNames=@($first|ForEach-Object {$_.Current.AutomationId})
  foreach($child in $first){Walk-Category $child $current}
  $second=@(Find-Direct $category)
  $secondNames=@($second|ForEach-Object {$_.Current.AutomationId})
  $visited.Add([ordered]@{kind='category';ui_id=$aid;path=$current;name=$name;direct_children=$initialNames;rechecked_children=$secondNames;child_counts_match=(@($initialNames).Count -eq @($secondNames).Count -and !(Compare-Object $initialNames $secondNames));expanded_state=$p.Current.ExpandCollapseState.ToString()})
  if($initialNames.Count -eq 0){$errors.Add('Expanded category has zero direct children: '+($current -join '/'))}
  if($initialNames.Count -ne $secondNames.Count -or (Compare-Object $initialNames $secondNames)){$errors.Add('Direct children changed during inspection: '+($current -join '/'))}
 }catch{$errors.Add('Inspection error: '+($current -join '/')+' '+$_.Exception.GetType().Name)}
 finally{if($initial -eq 'Collapsed'){try{$p.Collapse()}catch{$errors.Add('Unable to restore: '+$aid)}}}
}
$original=@(Find-Direct $tree)
$originalIds=@($original|ForEach-Object {$_.Current.AutomationId})
# Tree view virtualizes categories. The first snapshot is incomplete when scrolled.
# Use deterministic ScrollPattern sweeps and gather all top-level IDs, then revisit categories.
$discoveredTop=New-Object 'System.Collections.Generic.Dictionary[string,object]'
foreach($cat in $original) {
 $id=$cat.Current.AutomationId
 if(!$discoveredTop.ContainsKey($id)){$discoveredTop.Add($id,$cat)}
}
$treeScroll=$null
try{$treeScroll=$tree.GetCurrentPattern([System.Windows.Automation.ScrollPattern]::Pattern)}catch{}
if($treeScroll -and $treeScroll.Current.VerticallyScrollable){
 $startPercent=$treeScroll.Current.VerticalScrollPercent
 for($pct=0;$pct -le 100;$pct+=10){
  $treeScroll.SetScrollPercent([System.Windows.Automation.ScrollPattern]::NoScroll,[double]$pct)
  Start-Sleep -Milliseconds 180
  foreach($cat in @(Find-Direct $tree)){
   $id=$cat.Current.AutomationId
   if($id -and !$discoveredTop.ContainsKey($id)){$discoveredTop.Add($id,$cat)}
  }
 }
 $treeScroll.SetScrollPercent([System.Windows.Automation.ScrollPattern]::NoScroll,$startPercent)
 Start-Sleep -Milliseconds 180
}
$allTopIds=@($discoveredTop.Keys | Sort-Object)
$original=@($discoveredTop.Values)
$beforeTreePatterns=@($tree.GetSupportedPatterns()|ForEach-Object {$_.ProgrammaticName})
$scrollInfo=[ordered]@{supported=($beforeTreePatterns -contains 'ScrollPatternIdentifiers.Pattern');vertical_scroll_percent_before=$null;vertical_scroll_percent_after=$null;vertical_view_size=$null;scrolled=$false;return_to_start=$false}
$scroll=$null
if($scrollInfo.supported){try{
 $scroll=$tree.GetCurrentPattern([System.Windows.Automation.ScrollPattern]::Pattern)
 $scrollInfo.vertical_scroll_percent_before=$scroll.Current.VerticalScrollPercent
 $scrollInfo.vertical_view_size=$scroll.Current.VerticalViewSize
}catch{$errors.Add('ScrollPattern unavailable despite support')}}
foreach($cat in $original){
 try{$cat.GetCurrentPattern([System.Windows.Automation.ScrollItemPattern]::Pattern).ScrollIntoView()}catch{}
 Walk-Category $cat @()
}
# A second structural verification is independent of per-category recursive walk.
$topAfter=@(Find-Direct $tree)
$topAfterIds=@($topAfter|ForEach-Object {$_.Current.AutomationId})
$revisitTop=New-Object 'System.Collections.Generic.HashSet[string]'
for($pct=0;$pct -le 100;$pct+=10){
 if($treeScroll -and $treeScroll.Current.VerticallyScrollable){
  $treeScroll.SetScrollPercent([System.Windows.Automation.ScrollPattern]::NoScroll,[double]$pct)
  Start-Sleep -Milliseconds 100
 }
 foreach($cat in @(Find-Direct $tree)){[void]$revisitTop.Add($cat.Current.AutomationId)}
}
$topAfterIds=@(@($revisitTop | ForEach-Object {$_})|Sort-Object)
if($scroll -and $scroll.Current.VerticallyScrollable){
 try{
  $old=$scroll.Current.VerticalScrollPercent
  $scroll.SetScrollPercent([System.Windows.Automation.ScrollPattern]::NoScroll,100)
  Start-Sleep -Milliseconds 250
  $atEnd=@(Find-Direct $tree|ForEach-Object {$_.Current.AutomationId})
  $scrollInfo.vertical_scroll_percent_after=$scroll.Current.VerticalScrollPercent
  $scrollInfo.scrolled=$true
  $scroll.SetScrollPercent([System.Windows.Automation.ScrollPattern]::NoScroll,$old)
  $scrollInfo.return_to_start=$true
  $scrollInfo.top_ids_at_end=$atEnd
 }catch{$errors.Add('Scrollable tree end-point probe failed: '+$_.Exception.GetType().Name)}
}
$endTop=@(Find-Direct $tree|ForEach-Object {$_.Current.AutomationId})
$actionRecords=@($visited|Where-Object kind -eq 'action')
$categoryRecords=@($visited|Where-Object kind -eq 'category')
$uniqueActions=@($actionRecords|ForEach-Object {$_.path -join '/'}|Sort-Object -Unique)
$uniqueCategories=@($categoryRecords|ForEach-Object {$_.path -join '/'}|Sort-Object -Unique)
$raw=[ordered]@{
 schema_version='1.0'
 observed_at=[DateTime]::UtcNow.ToString('o')
 observed_version=$version
 version_is_execution_requirement=$false
 method='Independent read-only UIA second enumeration with expanded-tree direct-child stability and ScrollPattern end probe'
 recorded_actions=$actionRecords.Count
 unique_actions=$uniqueActions.Count
 recorded_categories=$categoryRecords.Count
 unique_categories=$uniqueCategories.Count
 top_level_ids_initial_view=$originalIds
 top_level_ids_discovered_all_positions=$allTopIds
 top_level_ids_after=$topAfterIds
 top_level_ids_end=$endTop
 top_level_counts_reconciled=($allTopIds.Count -eq $topAfterIds.Count -and !(Compare-Object $allTopIds $topAfterIds))
 scroll=$scrollInfo
 records=@($visited.ToArray())
 errors=@($errors.ToArray())
 limitations=@('A tree that dynamically loads further items only after changing search/filter or extension context may expose additional actions','Tree enumeration cannot establish universal action count on other installations','Availability to execute each action not tested','No action dialog opened or action executed')
}
if($PersistEvidence){
 $dest=Join-Path $PSScriptRoot 'phase03_coverage_check.json'
 $raw|ConvertTo-Json -Depth 20|Set-Content -LiteralPath $dest -Encoding UTF8
}
[ordered]@{observed_version=$version;main_categories=$original.Count;categories=$categoryRecords.Count;actions=$actionRecords.Count;unique_actions=$uniqueActions.Count;unique_categories=$uniqueCategories.Count;top_level_counts_reconciled=$raw.top_level_counts_reconciled;scroll=$scrollInfo;errors=@($errors.ToArray());evidence_file=if($PersistEvidence){'03_actions/phase03_coverage_check.json'}else{$null}}|ConvertTo-Json -Depth 14

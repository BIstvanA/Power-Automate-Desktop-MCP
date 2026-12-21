param(
 [ValidateSet('inspect','select','invoke','expand','collapse','escape')]
 [string]$Mode = 'inspect',
 [string]$Target = 'console',
 [string]$Id = '',
 [int]$MaxDepth = 13,
 [int]$MaxNodes = 750,
 [string]$EvidenceName = ''
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
Add-Type -AssemblyName System.Windows.Forms
$script:walker = [System.Windows.Automation.TreeWalker]::ControlViewWalker
$script:nodes = New-Object System.Collections.Generic.List[object]
$script:n = 0
$script:known = @('Power Automate','View account','Minimize','Restore','Maximize','Close window','New','New flow','Create','Create new flow','Cancel','Back','Save','Home','Flows','Examples','Templates','Tests','Desktop flows','My flows','Shared with me','Settings','Help','About','Refresh','Search','Search flows','Run','Stop','Edit','Delete','Rename','More','Import','Export','Open','Details','Continue','Next','Close','OK','Yes','No','Confirm','Learn more','Actions','Variables','Subflows','UI elements','Images','Main','Flow','New subflow','Add','Debug','Run next action','Step into','Step over','Errors','Error','Input/output variables','Search actions','Output','Input','Flow variables','Environment','Environment variables','Properties','General','Advanced','Options','Preferences','Keyboard shortcuts','Show','Hide','Expand','Collapse','Sort','Filter','Add action','Flows','Recents','Cloud flows','Recent','All','Favorites','Menu','Flow name','Description','Create desktop flow','Desktop flow','Create flow','Start','Finish','New desktop flow','Select','Search templates','Help center','Documentation','Release notes','Documentation','About Power Automate')
function SafeName($current) {
 $t = $current.ControlType.ProgrammaticName
 if($t -match '(Text|Edit|DataItem|ListItem|Document|Table|DataGrid)') { return $null }
 $name = $current.Name
 if($name -and $name -in $script:known) { return $name }
 return $null
}
function SafeId([string]$a) {
 if(!$a -or $a.Length -gt 100 -or $a -match '[\\/@:]|[0-9a-f]{8}-[0-9a-f]{4}|[\r\n]') { return $null }
 return $a
}
function Children($el) {
 $arr = New-Object System.Collections.Generic.List[object]
 $child=$script:walker.GetFirstChild($el)
 $i=0
 while($null -ne $child -and $i -lt 100) {
   $arr.Add($child)
   $child=$script:walker.GetNextSibling($child)
   $i++
 }
 return $arr.ToArray()
}
function Walk($el,$depth,$parent,$scope) {
 if($script:n -ge $MaxNodes -or $depth -gt $MaxDepth){return}
 $c = $el.Current
 $typ = $c.ControlType.ProgrammaticName
 if($typ -match 'DataItem|ListItem|Document') {return}
 $script:n++
 $index=$script:n
 $a=SafeId $c.AutomationId
 $name=SafeName $c
 $pattern=@()
 try{$pattern=@($el.GetSupportedPatterns()|ForEach-Object {$_.ProgrammaticName})}catch{}
 $record=[ordered]@{
  node=$index;parent=$parent;scope=$scope;depth=$depth;name=$name;
  automation_id=$a;control_type=$typ;class=$c.ClassName;
  enabled=$c.IsEnabled;offscreen=$c.IsOffscreen;
  supported_patterns=$pattern
 }
 $script:nodes.Add($record)
 foreach($child in (Children $el)) {
   if($script:n -ge $MaxNodes){break}
   Walk $child ($depth+1) $index $scope
 }
}
$processes=@(Get-Process | Where-Object {$_.ProcessName -in @('PAD.Console.Host','PAD.Designer')})
if($Target -eq 'console'){$processes=@($processes|Where-Object {$_.ProcessName -eq 'PAD.Console.Host'})}
if($Target -eq 'designer'){$processes=@($processes|Where-Object {$_.ProcessName -eq 'PAD.Designer'})}
$ids=@($processes|ForEach-Object {$_.Id})
$desktop=[System.Windows.Automation.AutomationElement]::RootElement
$windows=@($desktop.FindAll([System.Windows.Automation.TreeScope]::Children,[System.Windows.Automation.Condition]::TrueCondition) | Where-Object {$_.Current.ProcessId -in $ids})
$operation=[ordered]@{mode=$Mode;id=$Id;performed=$false;result='not_requested'}
if($Mode -ne 'inspect') {
 if($Mode -eq 'escape') {
  [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
  $operation.performed=$true
  $operation.result='Escape sent to foreground; verify current application state'
 } else {
  if(!$Id){throw 'Id required for action'}
  $cond=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::AutomationIdProperty,$Id)
  $hits=New-Object System.Collections.Generic.List[object]
  foreach($window in $windows) {
   foreach($hit in $window.FindAll([System.Windows.Automation.TreeScope]::Subtree,$cond)) {$hits.Add($hit)}
  }
  if($hits.Count -ne 1){throw "Expected exactly one element for automation ID '$Id'; found $($hits.Count)"}
  $el=$hits[0]
  if($Mode -eq 'select') {
   $obj=$el.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern)
   $obj.Select()
  } elseif($Mode -eq 'invoke') {
   $obj=$el.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern)
   $obj.Invoke()
  } elseif($Mode -eq 'expand' -or $Mode -eq 'collapse') {
   $obj=$el.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern)
   if($Mode -eq 'expand'){$obj.Expand()}else{$obj.Collapse()}
  }
  $operation.performed=$true
  $operation.result='UIA pattern called; verify resulting UI'
 }
 Start-Sleep -Milliseconds 500
 $windows=@($desktop.FindAll([System.Windows.Automation.TreeScope]::Children,[System.Windows.Automation.Condition]::TrueCondition)|Where-Object {$_.Current.ProcessId -in $ids})
}
foreach($win in $windows) {
 $scope='process:'+([string]$win.Current.ProcessId)
 Walk $win 0 $null $scope
}
$currentVersions=@($processes|Where-Object {$_.FileVersion}|ForEach-Object {$_.FileVersion}|Sort-Object -Unique)
$activeVersion=if($currentVersions.Count -eq 1){$currentVersions[0]}else{$null}
$now=[DateTime]::UtcNow.ToString('o')
$dataset=[ordered]@{
 schema_version='1.0';observed_at=$now;
 source='Read-only UI Automation ControlView; optional explicit UI navigation';
 pad_version=$activeVersion;
 target=$Target;operation=$operation;
 nodes=@($script:nodes.ToArray());
 scope=@{windows=$windows.Count;depth_limit=$MaxDepth;node_limit=$MaxNodes;dynamic_content_redacted=$true};
 limitations=@('UI labels allowlisted and text/flow rows excluded to avoid personal or production data','Only currently instantiated controls; virtualized and collapsed controls may be absent','Selector and pattern presence do not prove navigation behavior','No screenshot captured')
}
if($EvidenceName) {
 $dir=Join-Path (Split-Path -Parent $PSScriptRoot) '10_evidence\ui_trees'
 New-Item -ItemType Directory -Force $dir|Out-Null
 $safe=[IO.Path]::GetFileName($EvidenceName)
 $dataset|ConvertTo-Json -Depth 20|Set-Content -LiteralPath (Join-Path $dir $safe) -Encoding UTF8
}
$selected=@($script:nodes|Where-Object {$_.automation_id -or $_.name}|ForEach-Object {
 [ordered]@{node=$_.node;parent=$_.parent;depth=$_.depth;name=$_.name;automation_id=$_.automation_id;type=$_.control_type;class=$_.class;enabled=$_.enabled;offscreen=$_.offscreen;patterns=$_.supported_patterns}
})
[ordered]@{observed_at=$now;operation=$operation;target=$Target;windows=$windows.Count;nodes=$script:n;selected=$selected;file=$EvidenceName}|ConvertTo-Json -Depth 15
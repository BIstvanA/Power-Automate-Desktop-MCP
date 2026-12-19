param(
 [Parameter(Mandatory=$true)][string]$IntentId,
 [switch]$SaveRuntime
)
# Read-only runtime verifier: no navigation, clicks, flow execution, or settings changes.
$ErrorActionPreference='Stop'
$kb=Split-Path -Parent $PSScriptRoot
$idx=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'SEMANTIC_NAVIGATION_INDEX.json') -Raw|ConvertFrom-Json
$cat=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'INTERFACE_CATALOG.json') -Raw|ConvertFrom-Json
$intent=@($idx.intents|Where-Object {$_.intent_id -eq $IntentId})
if($intent.Count -ne 1){throw "Unknown or ambiguous intent ID: $IntentId"}
$intent=$intent[0]
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$root=[System.Windows.Automation.AutomationElement]::RootElement
$windows=@($root.FindAll([System.Windows.Automation.TreeScope]::Children,[System.Windows.Automation.Condition]::TrueCondition))
$rootIds=if($intent.surface -eq 'console'){@('ConsoleMainWindow')}else{@('DesignerMainWindow')}
$candidates=@($windows|Where-Object {$_.Current.AutomationId -in $rootIds -and $_.Current.ControlType -eq [System.Windows.Automation.ControlType]::Window})
$result=[ordered]@{
 schema_version='1.0';intent_id=$IntentId;surface=$intent.surface;intent_status=$intent.status;
 observed_version_is_execution_requirement=$false;
 runtime_version=$null;version_assessment='unknown';
 window_assessment='unresolved';checked_at=[DateTime]::UtcNow.ToString('o');
 action_performed='none_read_only';checks=@();overall='not_ready'
}
if($candidates.Count -ne 1){
 $result.window_assessment="window_candidate_count_$($candidates.Count)"
 $result.overall='requires_targeted_window_discovery'
 $result|ConvertTo-Json -Depth 14
 return
}
$window=$candidates[0]
$result.window_assessment='unique_accessible_window_found'
try {
 $proc=Get-Process -Id $window.Current.ProcessId -ErrorAction Stop
 $result.runtime_version=$proc.FileVersion
}catch {}
$observed=@($cat.historically_observed_versions)
$result.version_assessment=if(!$result.runtime_version){'runtime_version_unknown_require_targeted_verification'}elseif($result.runtime_version -in $observed){'historically_observed_still_validate_live_selectors'}else{'unobserved_version_targeted_revalidation_required'}
$records=@{}
foreach($r in $cat.records){$records[$r.record_id]=$r}
$walker=[System.Windows.Automation.TreeWalker]::ControlViewWalker
function Ancestor-Ids($item){
 $anc=New-Object 'System.Collections.Generic.List[string]'
 $p=$walker.GetParent($item);$i=0
 while($null -ne $p -and $i -lt 35){
  if($p.Current.AutomationId){$anc.Insert(0,$p.Current.AutomationId)}
  $p=$walker.GetParent($p);$i++
 }
 return @($anc.ToArray())
}
function Has-OrderedAncestors([string[]]$expected,[string[]]$actual){
 if(!$expected -or !$expected.Count){return $true}
 $pos=0
 foreach($x in $actual){if($pos -lt $expected.Count -and $x -eq $expected[$pos]){$pos++}}
 return ($pos -eq $expected.Count)
}
function Verify-RefIds([string[]]$refs,[string]$expectedId,[string]$operation){
 $out=New-Object 'System.Collections.Generic.List[object]'
 $cache=New-Object 'System.Collections.Generic.HashSet[string]'
 foreach($ref in $refs){
  if(!$records.ContainsKey($ref)){continue}
  $r=$records[$ref];$locator=$r.locator
  if(!$locator.automation_id -or $locator.automation_id -ne $expectedId){continue}
  $cond=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::AutomationIdProperty,$locator.automation_id)
  $hits=$window.FindAll([System.Windows.Automation.TreeScope]::Subtree,$cond)
  foreach($el in $hits){
   if($el.Current.ControlType.ProgrammaticName -ne $locator.control_type){continue}
   $anc=@(Ancestor-Ids $el)
   if(!(Has-OrderedAncestors -expected $locator.ancestor_automation_ids -actual $anc)){continue}
   $key=([string]::Join(',',@($el.GetRuntimeId())))
   if($cache.Add($key)){
    $patterns=@($el.GetSupportedPatterns()|ForEach-Object {$_.ProgrammaticName})
    $need=if($operation -eq 'select'){'SelectionItemPatternIdentifiers.Pattern'}elseif($operation -eq 'invoke'){'InvokePatternIdentifiers.Pattern'}elseif($operation -eq 'expand'){'ExpandCollapsePatternIdentifiers.Pattern'}else{$null}
    $supported=(!$need -or $need -in $patterns)
    $out.Add([ordered]@{automation_id=$expectedId;control_type=$locator.control_type;matched_record_id=$ref;enabled=$el.Current.IsEnabled;visible=(-not $el.Current.IsOffscreen);required_pattern_exposed=$supported})
   }
  }
 }
 return @($out.ToArray())
}
$checks=@()
foreach($step in $intent.steps){
 $found=@(Verify-RefIds -refs $step.target_record_ids -expectedId $step.target_automation_id -operation $step.operation)
 $resultText=if($found.Count -eq 0){'not_instantiated_or_selector_incompatible'}elseif($found.Count -gt 1){'ambiguous_multiple_live_matches'}elseif(!$found[0].visible){'currently_offscreen'}elseif(!$found[0].enabled){'currently_disabled'}elseif(!$found[0].required_pattern_exposed){'required_UIA_pattern_not_exposed'}else{'unique_locator_and_pattern_verified_in_current_UI'}
 $checks+=([ordered]@{
 operation=$step.operation;automation_id=$step.target_automation_id;
 verification=$resultText;match_count=$found.Count;expected_dialog_or_panel=$step.expected_automation_id;
 enabled=if($found.Count -eq 1){$found[0].enabled}else{$null};
 visible=if($found.Count -eq 1){$found[0].visible}else{$null};
 required_pattern_exposed=if($found.Count -eq 1){$found[0].required_pattern_exposed}else{$null};
 step_executed=$false
 })
}
$result.checks=$checks
$result.overall=if($intent.status -match '^blocked'){'blocked_historical_gap'}elseif(@($checks|Where-Object {$_.verification -ne 'unique_locator_and_pattern_verified_in_current_UI'}).Count -eq 0){'candidate_ready_after_live_selector_checks'}else{'targeted_revalidation_or_navigation_required'}
if($SaveRuntime){
 $folder=Join-Path $kb '01_environment/runtime'
 New-Item -ItemType Directory -Force $folder|Out-Null
 $result|ConvertTo-Json -Depth 14|Set-Content (Join-Path $folder 'last_interface_intent_check.json') -Encoding UTF8
}
$result|ConvertTo-Json -Depth 14
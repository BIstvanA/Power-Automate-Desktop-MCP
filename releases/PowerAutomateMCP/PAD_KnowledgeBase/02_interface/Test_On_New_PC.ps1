param(
 [switch]$PersistResult
)
# Read-only portable smoke test. Run on any Windows PC with PAD and this KB.
# The path and running version are dynamically discovered. No flow is executed.
$ErrorActionPreference='Stop'
$kb=Split-Path -Parent $PSScriptRoot
$discovery=Join-Path $kb '01_environment/Discover_Environment.ps1'
$resolver=Join-Path $PSScriptRoot 'Resolve_Interface_Intent.ps1'
$reportFile=Join-Path $PSScriptRoot 'PHASE_02_VALIDATION_REPORT.json'
if(!(Test-Path $discovery)){throw 'Missing relative environment discovery script'}
if(!(Test-Path $resolver)){throw 'Missing relative interface resolver'}
$envProfile=(& $discovery -NoWrite | ConvertFrom-Json)
$report=Get-Content $reportFile -Raw|ConvertFrom-Json
$results=@()
foreach($id in @('pad.console.open_flows','pad.console.help','pad.designer.variables','pad.designer.actions','pad.designer.ui_elements','pad.designer.images','pad.designer.subflows')){
 try {
  $x=(& $resolver -IntentId $id | ConvertFrom-Json)
  $results+=@{intent_id=$id;window_assessment=$x.window_assessment;version_assessment=$x.version_assessment;runtime_result=$x.overall;live_steps=@($x.checks|ForEach-Object {@{id=$_.automation_id;verification=$_.verification}})}
 }catch {
  $results+=@{intent_id=$id;runtime_result='inspection_error';error_type=$_.Exception.GetType().Name}
 }
}
$out=[ordered]@{
 schema_version='1.0';checked_at=[DateTime]::UtcNow.ToString('o')
 execution_mode='read_only'
 current_pad_version=$envProfile.pad_version
 current_pad_version_is_execution_requirement=$false
 catalog_schema_validation_status=$report.status
 installed_compatibility=$envProfile.compatibility
 checks=$results
 physical_second_pc_claim='not_auto_verified'
 limitations=@(
 'This script does not identify whether the machine differs from the original authoring PC',
 'Designer intent checks require an open Designer window; absence is not a failure of the catalog',
 'Running a navigation command is not part of this test',
 'Labels, permissions, licensing and advanced action behavior require separate validation'
 )
}
if($PersistResult){
 $dest=Join-Path $kb '01_environment/runtime'
 New-Item -ItemType Directory -Force $dest|Out-Null
 $out|ConvertTo-Json -Depth 20|Set-Content (Join-Path $dest 'portability_smoke_test.json') -Encoding UTF8
}
$out|ConvertTo-Json -Depth 20
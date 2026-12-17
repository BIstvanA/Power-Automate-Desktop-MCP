$ErrorActionPreference='Stop'
$kb=Split-Path -Parent $PSScriptRoot
$ev=Join-Path $kb '10_evidence/ui_trees'
$out=Join-Path $PSScriptRoot 'observations'
New-Item -ItemType Directory -Force $out|Out-Null
$index=@()
foreach($f in Get-ChildItem $ev -Filter 'phase_02*.json'){
 $o=Get-Content $f.FullName -Raw|ConvertFrom-Json
 $records=@()
 if($o.nodes){
 $by=@{};foreach($n in $o.nodes){$by[[string]$n.node]=$n}
 $records=@(foreach($n in $o.nodes){if(!$n.automation_id){continue};$anc=@();$p=$n;$i=0;while($p.parent -and $i -lt 30){$p=$by[[string]$p.parent];if(!$p){break};if($p.automation_id){$anc=@($p.automation_id)+$anc};$i++};[ordered]@{automation_id=$n.automation_id;ancestor_ids=$anc;control_type=$n.control_type;name=$n.name;patterns=@($n.supported_patterns);verification_status='inspected';requires_runtime_unique_match=$true}})
 }elseif($o.records){$records=@($o.records)}
 $name=$f.BaseName
 $doc=[ordered]@{schema_version='1.0';observed_version=$o.pad_version;observed_at=$o.observed_at;source='Historical UI Automation observation';version_is_execution_requirement=$false;records=$records;operation=$o.operation;limitations=@('Historical observations only; validate against current environment','No behavior inferred from pattern presence')}
 $doc|ConvertTo-Json -Depth 25|Set-Content (Join-Path $out ($name+'.json')) -Encoding UTF8
 $lines=@('# '+$name,'','Observed version: '+$o.pad_version,'','Historical evidence only. Resolve active window and require unique selector match.','','| Automation ID | Role | Ancestors |','|---|---|---|')
 foreach($r in $records){if($r.automation_id){$lines+=('| '+$r.automation_id+' | '+$r.control_type+' | '+($r.ancestor_ids -join ' > ')+' |')}}
 if($o.records -and !$o.nodes){foreach($m in $o.records){$lines+=@('','## '+$m.menu);foreach($item in $m.items){if($item.accelerator_key){$lines+=('- '+$item.name+': '+$item.accelerator_key)}}}}
 $lines|Set-Content (Join-Path $out ($name+'.md')) -Encoding UTF8
 $index+=@{id=$name;observed_version=$o.pad_version;records=$records.Count;file=('02_interface/observations/'+$name+'.json')}
}
$index|ConvertTo-Json -Depth 8|Set-Content (Join-Path $PSScriptRoot 'OBSERVATION_INDEX.json') -Encoding UTF8
$bad=@();foreach($f in Get-ChildItem $out -Filter '*.json'){try{$s=Get-Content $f.FullName -Raw;$null=$s|ConvertFrom-Json -ErrorAction Stop;if($s -match 'C:\\Users\\|process:\d+|"pid"\s*:|"handle"\s*:'){$bad+=$f.Name}}catch{$bad+=$f.Name}}
[pscustomobject]@{snapshots=$index.Count;records=($index|ForEach-Object {$_.records}|Measure-Object -Sum).Sum;validation_flags=$bad}|ConvertTo-Json

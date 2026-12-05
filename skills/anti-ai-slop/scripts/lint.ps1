# lint.ps1 - anti-ai-slop check (ASCII only on purpose: PS 5.1 reads .ps1 as GBK)
param(
  [Parameter(Mandatory=$true)][string]$Target,
  [string]$Genre = 'modern-minimal'
)
$lint = 'F:\cc\products\design-skills\hallmark\skills\hallmark\scripts\sloplint.mjs'
if(-not (Test-Path $lint)){ Write-Host "sloplint missing: $lint"; exit 1 }
if(-not (Test-Path $Target)){ Write-Host "target missing: $Target"; exit 1 }

$out = & node $lint $Target --genre $Genre 2>&1
$lines = $out -split "`n"

$fail = ($lines | Select-String -Pattern '^\s+FAIL').Count
$warn = ($lines | Select-String -Pattern '^\s+WARN').Count
Write-Host "target: $Target"
Write-Host "FAIL: $fail   WARN: $warn"
Write-Host ""
Write-Host "by rule:"
$lines | Select-String -Pattern '^\s+(FAIL|WARN)\s+([0-9a-z]+)' |
  ForEach-Object { $_.Matches[0].Groups[2].Value } |
  Group-Object | Sort-Object Count -Descending |
  Select-Object -First 12 @{n='count';e={$_.Count}},Name | Format-Table -AutoSize | Out-String | Write-Host

$labels = [ordered]@{ '48'='tokens(legacy)'; '54'='eyebrow'; '63'='mid-dot / dots'; '67'='tracked caps';
             '33'='svg a11y'; '34'='overflow-x'; '27'='reduced-motion'; '39a'='focus / disabled'; '19'='dash in copy'; '7a'='pure black' }
Write-Host "key findings:"
foreach($k in $labels.Keys){
  $hit = $lines | Select-String -Pattern "^\s+FAIL\s+$k\s" | Select-Object -First 3
  if($hit){ Write-Host ("--- {0} {1}" -f $k,$labels[$k]); $hit | ForEach-Object { Write-Host ("    " + $_.Line.Trim()) } }
}

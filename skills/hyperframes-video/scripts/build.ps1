param(
  [Parameter(Mandatory = $true)][string]$Script,
  [Parameter(Mandatory = $true)][string]$Out
)

$ErrorActionPreference = "Stop"
$builder = Join-Path $PSScriptRoot "build_project.py"
if (-not (Test-Path -LiteralPath $builder)) { throw "builder missing: $builder" }

& python $builder $Script --out $Out
if ($LASTEXITCODE -ne 0) { throw "build failed with exit code $LASTEXITCODE" }
Write-Output "BUILD OK -> $Out"

param(
  [Parameter(Mandatory = $true)][string]$Target,
  [string]$RepoPath = (Split-Path -Parent $PSScriptRoot)
)

$ErrorActionPreference = 'Stop'
$registryPath = Join-Path $RepoPath 'registry.json'
$core = Join-Path $RepoPath 'CORE.md'
if (-not (Test-Path -LiteralPath $registryPath)) { throw "registry missing: $registryPath" }
if (-not (Test-Path -LiteralPath $core)) { throw "core missing: $core" }

$registry = Get-Content -LiteralPath $registryPath -Raw -Encoding UTF8 | ConvertFrom-Json
New-Item -ItemType Directory -Force -Path $Target | Out-Null

foreach ($skill in $registry.skills) {
  $src = Join-Path $RepoPath $skill.path
  if (-not (Test-Path -LiteralPath $src)) { throw "skill source missing: $src" }
  $dest = Join-Path $Target $skill.name
  New-Item -ItemType Directory -Force -Path $dest | Out-Null

  Get-ChildItem -LiteralPath $src -Force | Where-Object { $_.Name -notin @('.git', 'node_modules') } | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $dest -Recurse -Force
  }
  if ($skill.name -eq 'capability-producer') {
    Copy-Item -LiteralPath $core -Destination (Join-Path $dest 'CORE.md') -Force
  }

  $stamp = [ordered]@{
    name = $skill.name
    version = $registry.version
    synced_at = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
    source = $RepoPath
  }
  $stamp | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $dest 'SYNC.json') -Encoding UTF8
  if (-not (Test-Path -LiteralPath (Join-Path $dest 'SKILL.md'))) { throw "sync failed: $($skill.name) SKILL.md missing" }
  Write-Output "SYNC OK -> $dest"
}

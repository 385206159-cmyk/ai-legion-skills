param(
  [Parameter(Mandatory = $true)][string]$Target,
  [string]$RepoPath = (Split-Path -Parent $PSScriptRoot)
)

$ErrorActionPreference = 'Stop'
$src = Join-Path $RepoPath 'skills\capability-producer'
$core = Join-Path $RepoPath 'CORE.md'
if (-not (Test-Path -LiteralPath $src)) { throw "skill source missing: $src" }
if (-not (Test-Path -LiteralPath $core)) { throw "core missing: $core" }

$dest = Join-Path $Target 'capability-producer'
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item -LiteralPath (Join-Path $src 'SKILL.md') -Destination (Join-Path $dest 'SKILL.md') -Force
$ref = Join-Path $src 'references'
if (Test-Path -LiteralPath $ref) {
  $refDest = Join-Path $dest 'references'
  New-Item -ItemType Directory -Force -Path $refDest | Out-Null
  Copy-Item -Path (Join-Path $ref '*') -Destination $refDest -Recurse -Force
}
Copy-Item -LiteralPath $core -Destination (Join-Path $dest 'CORE.md') -Force

$stamp = [ordered]@{
  name = 'capability-producer'
  version = '1.0.0'
  synced_at = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
  source = $RepoPath
}
$stamp | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $dest 'SYNC.json') -Encoding UTF8

if (-not (Test-Path -LiteralPath (Join-Path $dest 'SKILL.md'))) { throw 'sync failed: SKILL.md missing' }
if (-not (Test-Path -LiteralPath (Join-Path $dest 'CORE.md'))) { throw 'sync failed: CORE.md missing' }
Write-Output "SYNC OK -> $dest"

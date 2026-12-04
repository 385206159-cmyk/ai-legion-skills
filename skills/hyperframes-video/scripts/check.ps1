param(
  [Parameter(Mandatory = $true)][string]$Project,
  [ValidateSet("standard", "tiktok", "reels", "shorts", "off")][string]$SafeZone = "standard",
  [switch]$Json
)

$ErrorActionPreference = "Stop"
$Project = (Resolve-Path -LiteralPath $Project).Path
$runtime = if ($env:HYPERFRAMES_RUNTIME) { $env:HYPERFRAMES_RUNTIME } else { "F:\cc\products\_dsh_home\tools\hyperframes" }
$hf = Join-Path $runtime "node_modules\.bin\hyperframes.cmd"
if (-not (Test-Path -LiteralPath $hf)) { throw "HyperFrames CLI missing: $hf" }
$chrome = "C:\Program Files\Google\Chrome\Application\chrome.exe"
if (Test-Path -LiteralPath $chrome) { $env:HYPERFRAMES_BROWSER_PATH = $chrome }
$env:HYPERFRAMES_TELEMETRY = "0"

$argsList = @("check", $Project, "--safe-zone=$SafeZone")
if ($Json) { $argsList += "--json" }
& $hf @argsList
exit $LASTEXITCODE

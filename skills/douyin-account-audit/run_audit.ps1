param(
  [Parameter(Mandatory = $true)][string]$Link,
  [string]$Name = "account",
  [int]$Want = 6,
  [int]$Comments = 2,
  [int]$PerVideo = 100,
  [string]$Notes = ""
)

# One-command Douyin account audit: collect -> transcribe -> analyze -> HTML.
# Example:
#   powershell -ExecutionPolicy Bypass -File run_audit.ps1 -Link "https://v.douyin.com/xxx/" -Name "a_yu"
#
# Python must have playwright + sherpa-onnx + numpy (see SKILL.md "运行环境").

$ErrorActionPreference = 'Stop'
$PY = 'F:\AI漫剧生产线\工具\py311\python.exe'
$S = Join-Path $PSScriptRoot 'scripts'
$WORK = Join-Path 'F:\cc\products\_work\dy_audit' $Name

if (-not (Test-Path $PY)) { throw "python not found: $PY" }

& $PY (Join-Path $S 'dy_collect.py') $Link --out $WORK --want $Want --comments $Comments --comments-per-video $PerVideo
if ($LASTEXITCODE -ne 0) { throw "collect failed" }

& $PY (Join-Path $S 'dy_asr.py') (Join-Path $WORK 'videos') (Join-Path $WORK 'asr') --max-seg 6 --threads 6
if ($LASTEXITCODE -ne 0) { throw "asr failed" }

& $PY (Join-Path $S 'dy_analyze.py') --work $WORK --out (Join-Path $WORK 'report') --top 3
if ($LASTEXITCODE -ne 0) { throw "analyze failed" }

$htmlArgs = @((Join-Path $S 'dy_report_html.py'), '--work', $WORK, '--out', (Join-Path $WORK 'report\report.html'))
if ($Notes) { $htmlArgs += @('--notes', $Notes) }
& $PY @htmlArgs
if ($LASTEXITCODE -ne 0) { throw "html failed" }

Write-Output ("REPORT: " + (Join-Path $WORK 'report\report.html'))

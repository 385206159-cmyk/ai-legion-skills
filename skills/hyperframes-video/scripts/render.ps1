param(
  [Parameter(Mandatory = $true)][string]$Project,
  [string]$Output = "",
  [ValidateSet("draft", "looks", "delivery")][string]$Quality = "delivery",
  [int]$Fps = 30,
  [switch]$SkipCheck,
  [switch]$BrowserGpu
)

$ErrorActionPreference = "Stop"
$Project = (Resolve-Path -LiteralPath $Project).Path
$runtime = if ($env:HYPERFRAMES_RUNTIME) { $env:HYPERFRAMES_RUNTIME } else { "F:\cc\products\_dsh_home\tools\hyperframes" }
$hf = Join-Path $runtime "node_modules\.bin\hyperframes.cmd"
if (-not (Test-Path -LiteralPath $hf)) { throw "HyperFrames CLI missing: $hf" }

$chrome = "C:\Program Files\Google\Chrome\Application\chrome.exe"
if (Test-Path -LiteralPath $chrome) { $env:HYPERFRAMES_BROWSER_PATH = $chrome }
$env:HYPERFRAMES_TELEMETRY = "0"

if (-not $Output) {
  $name = Split-Path -Leaf $Project
  $renders = Join-Path $Project "renders"
  New-Item -ItemType Directory -Force -Path $renders | Out-Null
  $Output = Join-Path $renders ("{0}_{1}.mp4" -f $name, (Get-Date -Format "yyyyMMdd_HHmmss"))
}
$Output = [System.IO.Path]::GetFullPath($Output)
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Output) | Out-Null

if (-not $SkipCheck) {
  Write-Output "CHECK $Project"
  & $hf check $Project --safe-zone=standard
  if ($LASTEXITCODE -ne 0) { throw "HyperFrames check failed with exit code $LASTEXITCODE" }
}

$extra = @()
if (-not $BrowserGpu) { $extra += "--no-browser-gpu" }

Write-Output "RENDER $Project -> $Output"
& $hf render $Project -o $Output --fps $Fps --quality $Quality @extra
if ($LASTEXITCODE -ne 0) { throw "HyperFrames render failed with exit code $LASTEXITCODE" }
if (-not (Test-Path -LiteralPath $Output)) { throw "render output missing: $Output" }

$probe = & ffprobe -v error -show_entries format=duration,size,bit_rate -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels -of json $Output | ConvertFrom-Json
$video = $probe.streams | Where-Object { $_.codec_type -eq "video" } | Select-Object -First 1
$audio = $probe.streams | Where-Object { $_.codec_type -eq "audio" } | Select-Object -First 1
$duration = [double]$probe.format.duration
$size = [long]$probe.format.size
$sha = (Get-FileHash -LiteralPath $Output -Algorithm SHA256).Hash

$summary = [ordered]@{
  output = $Output
  duration_sec = [math]::Round($duration, 2)
  size_bytes = $size
  video = if ($video) { "{0} {1}x{2} {3}fps" -f $video.codec_name, $video.width, $video.height, $video.r_frame_rate } else { "none" }
  audio = if ($audio) { "{0} {1}Hz {2}ch" -f $audio.codec_name, $audio.sample_rate, $audio.channels } else { "none" }
  sha256 = $sha
  quality = $Quality
  fps = $Fps
}
$summary | ConvertTo-Json | Write-Output

if ($duration -lt 0.1) { throw "invalid duration: $duration" }
if (-not $video) { throw "no video stream: $Output" }
Write-Output "RENDER OK -> $Output"

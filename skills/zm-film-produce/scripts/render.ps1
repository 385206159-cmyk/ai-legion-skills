param(
  [Parameter(Mandatory=$true)][string]$FilmDir,
  [Parameter(Mandatory=$true)][string]$Composition,
  [Parameter(Mandatory=$true)][string]$Out,
  [string]$Audio = "",
  [int]$Concurrency = 4,
  [string]$Frames = "",
  [string]$BrowserExe = ""
)
# NOTE: keep this file pure ASCII. Windows PowerShell 5.1 reads BOM-less UTF-8 as ANSI,
# so any CJK character in a literal path breaks silently (Test-Path returns false).

# zm-film-produce / render.ps1
# One-shot: set headless browser -> remotion render -> optional audio swap -> ffprobe summary.
# Usage:
#   powershell -File render.ps1 -FilmDir <...\films\x\video> -Composition YouxinPromo -Out <...\out\final.mp4> -Audio <...\out\mix2.wav>

$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $FilmDir)) { throw "FilmDir not found: $FilmDir" }
$entry = Join-Path $FilmDir "src\index.ts"
if (-not (Test-Path -LiteralPath $entry)) { throw "entry not found: $entry" }

if ($BrowserExe -eq "") {
  $BrowserExe = Join-Path $env:USERPROFILE "zm-work\zm-promo-freedom\remotion\node_modules\.remotion\chrome-headless-shell\win64\chrome-headless-shell-win64\chrome-headless-shell.exe"
}

$nm = Join-Path $FilmDir "node_modules\remotion"
if (-not (Test-Path -LiteralPath $nm)) {
  $shared = Join-Path $env:USERPROFILE "zm-work\zm-promo-freedom\remotion\node_modules"
  throw "node_modules\remotion missing. Link it first:  cmd /c mklink /J `"$FilmDir\node_modules`" `"$shared`""
}

if (Test-Path -LiteralPath $BrowserExe) {
  $env:REMOTION_BROWSER_EXECUTABLE = $BrowserExe
  Write-Host "[browser] $BrowserExe"
} else {
  Write-Warning "browser exe not found, falling back to remotion auto-download"
}

$outDir = Split-Path -Parent $Out
if ($outDir -and -not (Test-Path -LiteralPath $outDir)) { New-Item -ItemType Directory -Force -Path $outDir | Out-Null }

Write-Host "[render] $Composition -> $Out"
$extra = @()
if ($Frames -ne "") { $extra += "--frames=$Frames"; Write-Host "[render] frames=$Frames (test slice)" }
Push-Location $FilmDir
try {
  & npx remotion render "src/index.ts" $Composition $Out --concurrency=$Concurrency @extra
  if ($LASTEXITCODE -ne 0) { throw "remotion render failed with exit $LASTEXITCODE" }
} finally {
  Pop-Location
}

if (-not (Test-Path -LiteralPath $Out)) { throw "render reported success but output missing: $Out" }

if ($Audio -ne "") {
  if (-not (Test-Path -LiteralPath $Audio)) { throw "Audio not found: $Audio" }
  $tmp = [IO.Path]::ChangeExtension($Out, ".tmp.mp4")
  Write-Host "[audio] swapping in $Audio (video stream copied, loudnorm applied)"
  & ffmpeg -y -loglevel error -i $Out -i $Audio -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -shortest -af loudnorm=I=-14:TP=-1.5:LRA=11 $tmp
  if ($LASTEXITCODE -ne 0) { throw "ffmpeg audio swap failed with exit $LASTEXITCODE" }
  Move-Item -LiteralPath $tmp -Destination $Out -Force
}

Write-Host "[probe]"
& ffprobe -v error -show_entries "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames" -of default=noprint_wrappers=1 $Out
Write-Host "[done] $Out"

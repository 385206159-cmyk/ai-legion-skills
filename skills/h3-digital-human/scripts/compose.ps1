param(
  [Parameter(Mandatory = $true)][string]$Video,      # H3 产出的 mp4
  [Parameter(Mandatory = $true)][string]$Audio,      # 已清洗的音轨 wav
  [Parameter(Mandatory = $true)][string]$OutDir,
  [string]$Name = 'digital_human',
  [int]$Fps = 24,
  [int]$Final = 1080,
  [switch]$SquareOnly,                               # 只出 1080 方图，不出竖版
  [string]$Ffmpeg = 'C:\Tools\ffmpeg\bin\ffmpeg.exe',
  [string]$Python = 'F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\.venv\Scripts\python.exe',
  [string]$SkillDir = (Split-Path -Parent $PSScriptRoot)
)

# H3 成片 → 拆帧 → RealESRGAN 超分 → 混回原细节 + 颗粒 → 合成 1080 方图 / 竖版 1080x1920
# 用法示例：
#   .\compose.ps1 -Video h3dna\sq_test_00001_.mp4 -Audio vo_clean.wav -OutDir .\out -Name 门店老板口播

$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$work = Join-Path $OutDir '_work'
$raw = Join-Path $work 'frames_raw'
$hdr = Join-Path $work 'frames_hd'
New-Item -ItemType Directory -Force -Path $raw | Out-Null
New-Item -ItemType Directory -Force -Path $hdr | Out-Null

Write-Output "[1/4] 拆帧"
& $Ffmpeg -y -hide_banner -loglevel error -i $Video -fps_mode passthrough (Join-Path $raw 'f_%04d.png')
$n = (Get-ChildItem $raw -Filter '*.png').Count
if ($n -eq 0) { throw "拆帧失败：$raw 没有 png" }
Write-Output "       $n 帧"

Write-Output "[2/4] RealESRGAN 超分"
& $Python (Join-Path $SkillDir 'scripts\upscale_realesrgan.py') --frames $raw --out $hdr --final $Final
$m = (Get-ChildItem $hdr -Filter '*.png').Count
if ($m -ne $n) { throw "超分帧数不符：$m / $n" }

$mix = "[1:v]scale=${Final}:${Final}:flags=bicubic[pl];" +
       "[0:v][pl]blend=all_expr='A*0.78+B*0.22',noise=alls=3:allf=t,unsharp=5:5:0.35:5:5:0.0,format=yuv420p"

$sq = Join-Path $OutDir "$Name`_方图${Final}.mp4"
Write-Output "[3/4] 合成 1080 方图"
& $Ffmpeg -y -hide_banner -loglevel error -framerate $Fps -i (Join-Path $hdr 'f_%04d.png') `
  -framerate $Fps -i (Join-Path $raw 'f_%04d.png') -i $Audio `
  -filter_complex "$mix[v]" -map '[v]' -map 2:a `
  -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 $sq
if (-not (Test-Path $sq)) { throw "方图合成失败" }

if (-not $SquareOnly) {
  $v2 = Join-Path $OutDir "$Name`_竖版${Final}.mp4"
  Write-Output "[4/4] 合成竖版 1080x1920（下方留字幕区）"
  # color 源必须显式给 r=$Fps，否则默认 25fps 会把整条 overlay 拉成 25fps（音画 4% 加速偏差）
  $fc = $mix + "[fg];color=c=0x0b0b0d:s=1080x1920:r=$Fps[bg];[bg][fg]overlay=0:0:shortest=1[v]"
  & $Ffmpeg -y -hide_banner -loglevel error -framerate $Fps -i (Join-Path $hdr 'f_%04d.png') `
    -framerate $Fps -i (Join-Path $raw 'f_%04d.png') -i $Audio `
    -filter_complex $fc -map '[v]' -map 2:a `
    -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 $v2
  if (-not (Test-Path $v2)) { throw "竖版合成失败" }
}

Write-Output ''
Write-Output '产出：'
Get-ChildItem $OutDir -Filter '*.mp4' | ForEach-Object {
  Write-Output ('  {0}  {1:N0} KB' -f $_.FullName, ($_.Length / 1KB))
}

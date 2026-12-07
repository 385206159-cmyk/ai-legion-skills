# 素材已在队列里生成时用：等齐 -> 裁 -> 渲染 -> 机检（不重新提交）
# 用法: pwsh -NoProfile -File finish_from_clips.ps1 -Slugs "ai-replace,no-inquiry" -Topics topics_v3.json
param(
  [string]$Slugs = 'ai-replace,no-inquiry',
  [string]$Topics = 'topics_v3.json',
  [int]$WaitMin = 120
)

$ErrorActionPreference = 'Stop'
$py   = 'F:\AI漫剧生产线\工具\py311\python.exe'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = 'F:\cc\products\ai-legion-skills\skills\geo-drama-pipeline'
$out3 = 'F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\output\drama3'
$logD = 'F:\cc\products\_work\drama'
New-Item -ItemType Directory -Force -Path $logD | Out-Null

function Log($m) { $t = Get-Date -Format 'HH:mm:ss'; "$t $m" | Tee-Object -FilePath $logD\finish.log -Append }

$start = Get-Date
Log "==== finish 开始 · $Slugs ===="

foreach ($slug in ($Slugs -split ',' | ForEach-Object { $_.Trim() })) {
  if (-not $slug) { continue }
  $man = "$root\_work\$slug\manifest.json"
  $m = Get-Content $man -Raw -Encoding UTF8 | ConvertFrom-Json
  $need = @($m.clips).Count
  $dir = "$out3\$slug"
  $deadline = (Get-Date).AddMinutes($WaitMin)

  while ($true) {
    $d = @(Get-ChildItem $dir -Filter 'n*_*.mp4' -File -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -ge $start })
    $got = @($d | ForEach-Object { ($_.Name -split '_')[0] } | Sort-Object -Unique).Count
    if ($got -ge $need) { Log "$slug 齐了 $got/$need"; break }
    if ((Get-Date) -gt $deadline) { throw "$slug 等了 $WaitMin 分钟只有 $got/$need 段" }
    Start-Sleep -Seconds 60
  }

  Log "$slug 开始裁"
  & pwsh -NoProfile -File "$here\crop_clips.ps1" -Slug $slug 2>&1 | Tee-Object -FilePath $logD\finish.log -Append

  Log "$slug 重算时间轴（复用配音）"
  & $py "$here\build_episode.py" --topic $slug --topics $Topics --no-tts 2>&1 | Tee-Object -FilePath $logD\finish.log -Append

  Log "$slug 开始渲染"
  & pwsh -NoProfile -File "$here\render_episode.ps1" -Slug $slug 2>&1 | Tee-Object -FilePath $logD\finish.log -Append

  Log "==== $slug 完成 ===="
}
Log "==== 全部完成 ===="

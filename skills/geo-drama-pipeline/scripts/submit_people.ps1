# 提交人物镜到本地 H3（音画联合）
# 用法: pwsh -File submit_people.ps1 -Slug price
param([Parameter(Mandatory=$true)][string]$Slug, [string]$Only = '')
# -Only 用字符串收（pwsh -File 会把 "2,3" 当一个字符串传进来，声明成 [int[]] 会绑定失败并静默跳过整轮）
$onlyNums = @()
if ($Only.Trim()) { $onlyNums = $Only -split ',' | ForEach-Object { [int]$_.Trim() } }

$ErrorActionPreference = 'Stop'
$py   = 'F:\AI漫剧生产线\工具\py311\python.exe'
$sub  = 'F:\cc\products\ai-legion-skills\skills\h3-digital-human\scripts\submit_h3.py'
$inDir = 'F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\input'
$man   = "F:\cc\products\ai-legion-skills\skills\geo-drama-pipeline\_work\$Slug\manifest.json"
$voDir = "F:\cc\products\ai-legion-skills\skills\promo-film\template\public\drama\vo\$Slug"

$m = Get-Content $man -Raw -Encoding UTF8 | ConvertFrom-Json
$LOCK = 'locked-off static camera, no zoom, no push-in, no dolly. No subtitles, no on-screen text, no captions, no watermark, clean frame. '
$TAIL = ' Chinese small business office, medium shot, natural daylight, photorealistic, sharp facial detail.'

foreach ($c in $m.clips) {
  if (@($onlyNums).Count -gt 0 -and $onlyNums -notcontains [int]$c.n) { continue }

  # 音频放进 ComfyUI input（不带中文名，避免编码问题）
  $src = Join-Path $voDir $c.audio
  $dst = Join-Path $inDir "$Slug-n$($c.n).mp3"
  Copy-Item $src $dst -Force

  $prompt = $LOCK + 'A Chinese office worker: ' + $c.visual + '.' + $TAIL
  $pidFile = "F:\cc\products\_work\drama\pid3\$Slug-n$($c.n).txt"
  New-Item -ItemType Directory -Force -Path (Split-Path $pidFile) | Out-Null

  & $py $sub --image $c.image --audio "$Slug-n$($c.n).mp3" --prompt $prompt `
      --seed $c.seed --length $c.length --prefix $c.prefix --port 8190 --pid-file $pidFile
}
Write-Host "`n[OK] 已提交 $Slug，产物将落在 ComfyUI\output\drama3\$Slug\"

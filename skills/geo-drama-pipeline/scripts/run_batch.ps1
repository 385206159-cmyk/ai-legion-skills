# 批量出片：话题池里任意几条，串行跑完整条流水线
# 用法: pwsh -File run_batch.ps1 -Slugs "ai-replace,no-inquiry"
param([Parameter(Mandatory=$true)][string]$Slugs)

$ErrorActionPreference = 'Stop'
$py   = 'F:\AI漫剧生产线\工具\py311\python.exe'
$sk   = 'F:\cc\products\ai-legion-skills\skills\geo-drama-pipeline'
$sub  = 'F:\cc\products\ai-legion-skills\skills\h3-digital-human\scripts\submit_h3.py'
$inDir= 'F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\input'
$outRoot = 'F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\output\drama3'
$tpl  = 'F:\cc\products\ai-legion-skills\skills\promo-film\template'
$base = 'http://127.0.0.1:8190'

function QCounts { (Invoke-WebRequest "$base/queue" -TimeoutSec 10 -UseBasicParsing).Content |
                   ConvertFrom-Json | ForEach-Object { @{run=$_.queue_running.Count; pend=$_.queue_pending.Count} } }

foreach ($slug in ($Slugs -split ',' | ForEach-Object { $_.Trim() })) {
  $log = "F:\cc\products\_work\drama\batch-$slug.log"
  New-Item -ItemType Directory -Force -Path (Split-Path $log) | Out-Null
  function Say($m) { $ts = (Get-Date).ToString('HH:mm:ss'); "$ts $m" | Tee-Object -FilePath $log -Append }

  Say "==== $slug 开始 ===="

  # 0) 等队列空，避免和别人的任务打架
  $t0 = Get-Date
  while (((QCounts).run) -gt 0 -and ((Get-Date) - $t0).TotalMinutes -lt 20) { Start-Sleep 30 }
  Say ("队列: run=" + (QCounts).run + " pend=" + (QCounts).pend)

  # 1) 配音 + 时间轴
  & $py "$sk\scripts\build_episode.py" --topic $slug 2>&1 | ForEach-Object { Say $_ }

  # 2) 先提交 n1，确认真在跑，再提其余
  $m = Get-Content "$sk\_work\$slug\manifest.json" -Raw -Encoding UTF8 | ConvertFrom-Json
  $LOCK = 'locked-off static camera, no zoom, no push-in, no dolly. No subtitles, no on-screen text, no captions, no watermark, clean frame. '
  $TAIL = ' Chinese small business office, medium shot, natural daylight, photorealistic, sharp facial detail.'
  $voDir = "F:\cc\products\ai-legion-skills\skills\promo-film\template\public\drama\vo\$slug"

  foreach ($c in $m.clips) {
    if ($c.n -ne 1 -and $c.n -ne 2) { continue }   # 先来两段，确认流水在动
    Copy-Item (Join-Path $voDir $c.audio) (Join-Path $inDir "$slug-n$($c.n).mp3") -Force
    & $py $sub --image $c.image --audio "$slug-n$($c.n).mp3" `
        --prompt ($LOCK + 'A Chinese office worker: ' + $c.visual + '.' + $TAIL) `
        --seed $c.seed --length $c.length --prefix $c.prefix --port 8190 `
        --pid-file "F:\cc\products\_work\drama\pid3\$slug-n$($c.n).txt" 2>&1 | ForEach-Object { Say $_ }
  }
  Start-Sleep 120
  Say ("提交两段后: run=" + (QCounts).run + " pend=" + (QCounts).pend)

  foreach ($c in $m.clips) {
    if ($c.n -eq 1 -or $c.n -eq 2) { continue }
    Copy-Item (Join-Path $voDir $c.audio) (Join-Path $inDir "$slug-n$($c.n).mp3") -Force
    & $py $sub --image $c.image --audio "$slug-n$($c.n).mp3" `
        --prompt ($LOCK + 'A Chinese office worker: ' + $c.visual + '.' + $TAIL) `
        --seed $c.seed --length $c.length --prefix $c.prefix --port 8190 `
        --pid-file "F:\cc\products\_work\drama\pid3\$slug-n$($c.n).txt" 2>&1 | ForEach-Object { Say $_ }
  }

  # 3) 等 7 段齐（卡死判据：25 分钟没有新文件就报错，不盲目等）
  $dir = Join-Path $outRoot $slug
  $lastChange = Get-Date; $lastCount = 0
  while ($true) {
    $n = if (Test-Path $dir) { (Get-ChildItem $dir -File -Filter '*.mp4').Count } else { 0 }
    if ($n -ge 7) { Say "7 段齐"; break }
    if ($n -ne $lastCount) { $lastCount = $n; $lastChange = Get-Date; Say "已出 $n/7" }
    if (((Get-Date) - $lastChange).TotalMinutes -gt 25) { throw "$slug 卡住：25 分钟无新片段，停在 $n/7" }
    Start-Sleep 45
  }

  # 4) 裁剪
  & pwsh -File "$sk\scripts\crop_clips.ps1" -Slug $slug 2>&1 | ForEach-Object { Say $_ }

  # 5) 渲染 + 响度 + 抽帧
  & pwsh -File "$sk\scripts\render_episode.ps1" -Slug $slug 2>&1 | ForEach-Object { Say $_ }

  # 6) 机检
  & $py "$sk\scripts\qa_check.py" --file "$tpl\out\$slug-final.mp4" --timeline "$sk\_work\$slug\timeline.ts" 2>&1 | ForEach-Object { Say $_ }

  Say "==== $slug 完成 ===="
}
Say "全部完成"

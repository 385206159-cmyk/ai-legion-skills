# 渲染 + 两遍响度归一 + 抽帧质检
# 用法: pwsh -File render_episode.ps1 -Slug price
param([Parameter(Mandatory=$true)][string]$Slug)

$ErrorActionPreference = 'Stop'
$tpl = 'F:\cc\products\ai-legion-skills\skills\promo-film\template'
$ff  = 'C:\Tools\ffmpeg\bin\ffmpeg.exe'
$fp  = 'C:\Tools\ffmpeg\bin\ffprobe.exe'
$chrome = 'C:\Program Files\Google\Chrome\Application\chrome.exe'

# 1) 用该话题的时间轴
Copy-Item "F:\cc\products\ai-legion-skills\skills\geo-drama-pipeline\_work\$Slug\timeline.ts" "$tpl\src\drama\timeline.ts" -Force
Set-Location $tpl

# 2) 渲染
& npx remotion render src/index.ts DramaAd "out\$Slug-raw.mp4" --codec=h264 --crf=18 --concurrency=4 --browser-executable="$chrome" 2>&1 | Select-Object -Last 2

# 3) 第一遍量
$log  = & $ff -hide_banner -i "out\$Slug-raw.mp4" -af loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json -f null - 2>&1
$txt  = ($log -join "`n")
$mi   = [regex]::Match($txt,'"input_i" : "([^"]+)"').Groups[1].Value
$mtp  = [regex]::Match($txt,'"input_tp" : "([^"]+)"').Groups[1].Value
$mlra = [regex]::Match($txt,'"input_lra" : "([^"]+)"').Groups[1].Value
$mth  = [regex]::Match($txt,'"input_thresh" : "([^"]+)"').Groups[1].Value
$moff = [regex]::Match($txt,'"target_offset" : "([^"]+)"').Groups[1].Value
Write-Host "measured I=$mi TP=$mtp LRA=$mlra"

# 4) 第二遍写
& $ff -y -i "out\$Slug-raw.mp4" -c:v copy `
  -af "loudnorm=I=-15:TP=-1.5:LRA=11:measured_I=${mi}:measured_TP=${mtp}:measured_LRA=${mlra}:measured_thresh=${mth}:offset=${moff}:linear=false" `
  -c:a aac -b:a 192k -ar 48000 "out\$Slug-final.mp4" 2>&1 | Select-Object -Last 1

if (-not (Test-Path "out\$Slug-final.mp4")) { throw "响度归一失败：out\$Slug-final.mp4 未生成" }

# 4b) 峰值兜底：两遍 loudnorm 后 TP 常落在 -1.45，补 -0.12dB 到 -1.5 以下，画面不重编码
$tp2 = & $ff -hide_banner -i "out\$Slug-final.mp4" -af loudnorm=print_format=json -f null - 2>&1
$tpv = [regex]::Match(($tp2 -join "`n"),'"input_tp" : "([^"]+)"').Groups[1].Value
if ([double]$tpv -gt -1.5) {
  & $ff -y -i "out\$Slug-final.mp4" -c:v copy -af "volume=-0.12dB" -c:a aac -b:a 192k -ar 48000 "out\$Slug-trim.mp4" 2>&1 | Select-Object -Last 1
  Move-Item "out\$Slug-trim.mp4" "out\$Slug-final.mp4" -Force
  Write-Host "峰值 $tpv -> 已补 -0.12dB"
}

# 5) 抽帧
$qa = "out\qa_$Slug"; New-Item -ItemType Directory -Force -Path $qa | Out-Null
foreach ($f in 226,282,352,478,560,700,850,1000) {
  & $ff -y -ss ($f/30) -i "out\$Slug-final.mp4" -frames:v 1 "$qa\f$f.png" 2>$null
}

& $fp -v error -show_entries format=duration,size -show_entries stream=nb_frames,width,height -of default=nw=1 "out\$Slug-final.mp4"
Write-Host "`n[OK] out\$Slug-final.mp4 ; 抽帧在 $qa"

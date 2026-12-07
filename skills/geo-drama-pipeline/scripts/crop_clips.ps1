# 裁素材：每段剪到「音频 + 0.15s」，话音落下即切
# 用法: pwsh -File crop_clips.ps1 -Slug price
param([Parameter(Mandatory=$true)][string]$Slug)

$ErrorActionPreference = 'Stop'
$ff  = 'C:\Tools\ffmpeg\bin\ffmpeg.exe'
$man = "F:\cc\products\ai-legion-skills\skills\geo-drama-pipeline\_work\$Slug\manifest.json"
$outDir = "F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\output\drama3\$Slug"
$h3Dir  = "F:\cc\products\ai-legion-skills\skills\promo-film\template\public\drama\h3v2\$Slug"
New-Item -ItemType Directory -Force -Path $h3Dir | Out-Null

$m = Get-Content $man -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($c in $m.clips) {
  # 取该段最新的一条（重出同一话题文件名会变成 _00002_，写死 _00001_ 会静默沿用旧素材）
  $src = (Get-ChildItem $outDir -Filter "n$($c.n)_*.mp4" -File -ErrorAction SilentlyContinue |
          Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
  if (-not $src) { Write-Host "缺少 n$($c.n) 素材，跳过"; continue }
  $dst = Join-Path $h3Dir "n$($c.n).mp4"
  & $ff -y -i $src -t $c.trim -c:v libx264 -crf 18 -pix_fmt yuv420p -an $dst 2>$null
  $len = (& 'C:\Tools\ffmpeg\bin\ffprobe.exe' -v error -show_entries format=duration -of default=nw=1:nk=1 $dst)
  Write-Host ("n{0} 裁到 {1}s -> {2}" -f $c.n, [math]::Round([double]$len, 2), $dst)
}

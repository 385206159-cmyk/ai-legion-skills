# run_monitor.ps1 —— 抖音行业爆款监控通用链：采集 -> 榜单 -> 归档 -> 飞书
# 用法：
#   .\run_monitor.ps1                                  # 默认线1：建站/独立站四词
#   .\run_monitor.ps1 -Topic '跨境独立站' -Kws '跨境电商','独立站','TikTok小店'
# 只读采集（Edge CDP 9223），不改账号、不发作品、不发私信。
param(
    [string]$Topic = '建站独立站',
    [string[]]$Kws  = @('做网站', '外贸建站', '独立站', '建站SaaS'),
    [string]$Slug   = 'line1',
    [switch]$Force
)
$ErrorActionPreference = 'Stop'
$ROOT  = 'F:\cc\products\_dsh_home'
$NODE  = "$ROOT\tools\node-v22.23.2-win-x64\node.exe"
$PY    = 'F:\AI漫剧生产线\工具\py311\python.exe'
$CLI   = 'C:\Users\李宜晋\AppData\Local\Doubao\User Data\Profile 2\sandbox_envs_dir\envs\0a372ad1-dd95-424f-b1b0-dae63a472fbe\override_dlcs\lark-cli.exe'
$ME    = 'ou_30962d8d4e2864c70b7a916c1a08b624'
$SCRIPT_DIR = $PSScriptRoot
$OUT   = "$ROOT\out"
$DAY   = Get-Date -Format 'yyyyMMdd'
$LOG   = "$OUT\line1_log.txt"
$SLUG  = $Slug

function Log($m) { Add-Content -Path $LOG -Value "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') [$SLUG] $m" -Encoding utf8 }

# 0) 当天已成功跑过就跳过（防重复采集触发风控；要重跑加 -Force）
$dailymd = "$OUT\daily\${SLUG}_$DAY.md"
if ((-not $Force) -and (Test-Path $dailymd)) {
    $age = (Get-Date) - (Get-Item $dailymd).LastWriteTime
    if ($age.TotalHours -lt 12) { Log "SKIP 当天已有有效日报 $($age.TotalHours.ToString('0.0'))h"; 'SKIP already done today'; exit 0 }
}

# 0.5) 探活：CDP 不通就用同一个已登录 profile 把 Edge 拉起来，仍不通才退出
$up = $false
try { $null = Invoke-RestMethod 'http://127.0.0.1:9223/json/version' -TimeoutSec 4; $up = $true } catch { }
if (-not $up) {
    & "$SCRIPT_DIR\keep_edge_9223.ps1" | Out-Null
    Start-Sleep -Seconds 6
    try { $null = Invoke-RestMethod 'http://127.0.0.1:9223/json/version' -TimeoutSec 5; $up = $true } catch { }
}
if (-not $up) { Log 'CDP_DOWN after keep'; exit 2 }

# 1) 采集
Push-Location "$ROOT\worker"
$env:KWOUT = "$OUT\kw_raw.json"
$env:NODE_PATH = "$ROOT\worker\node_modules"   # playwright-core 只装在这里，脚本在 skill 目录时靠它找模块
& $NODE "$SCRIPT_DIR\kw_collect.js" @Kws | Out-Host
Pop-Location

# 2) 解析：先写临时目录，验证过才落盘，避免空结果冲掉上一次有效榜单
$TMPD = "$OUT\tmp"
New-Item -ItemType Directory -Force -Path $TMPD | Out-Null
$env:HOTOUT = $TMPD
& $PY "$SCRIPT_DIR\parse_hot.py" | Out-Host

$j = Get-Content "$TMPD\hot_build.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$n = @($j.rows).Count

# 3) 零结果保护：宁可留昨天的，也不把好数据冲掉
if ($n -lt 10) {
    Log "LOW rows=$n （抖音搜索未返回结果，保留上一次有效榜单）"
    "LOW rows=$n"
    exit 3
}

# 4) 落盘 + 归档
Copy-Item "$TMPD\hot_build.md"   "$OUT\hot_build.md" -Force
Copy-Item "$TMPD\hot_build.json" "$OUT\hot_build.json" -Force
New-Item -ItemType Directory -Force -Path "$OUT\daily" | Out-Null
Copy-Item "$OUT\hot_build.md"   "$OUT\daily\${SLUG}_$DAY.md" -Force
Copy-Item "$OUT\hot_build.json" "$OUT\${SLUG}_lastgood.json" -Force

# 5) 飞书摘要（有数据才推）
$hot = @($j.hot)
$lines = @()
$lines += "$Topic · 近 7 天爆款（$(Get-Date -Format 'yyyy-MM-dd')）"
$lines += ""
$lines += "采集 $($Kws.Count) 词共 $n 条，过千赞且 7 天内 $($hot.Count) 条："
$i = 1
foreach ($h in ($hot | Select-Object -First 3)) {
    $lines += "$i. $($h.likes) 赞 | $($h.author) | $($h.title)"
    $i++
}
if ($hot.Count -eq 0) { $lines += "（今天没有新爆款，题材仍在吃老教程存量）" }
$lines += ""
$lines += "明细：$OUT\daily\${SLUG}_$DAY.md"
$msg = "$OUT\${SLUG}_push.md"
[IO.File]::WriteAllText($msg, ($lines -join "`n"), (New-Object Text.UTF8Encoding($false)))
Get-Content $msg -Raw -Encoding UTF8 | & $CLI im +messages-send --as user --user-id $ME --markdown - | Out-Null
Log "OK rows=$n hot=$($hot.Count) pushed"
"OK rows=$n hot=$($hot.Count) day=$DAY"

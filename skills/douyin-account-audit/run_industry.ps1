# 行业版一键跑：对标账号（可自动发现）→ 采集 → 转写 → 行业制作包
# 用法 A（自动找号，推荐）：
#   .\run_industry.ps1 -Industry 装企 -AutoDiscover 5 -Out "C:\Users\李宜晋\Doubao\chats\2026-12-05\new-chat-73"
# 用法 B（已有链接）：
#   .\run_industry.ps1 -Industry 装企 -Accounts @("https://v.douyin.com/AAA/") -Out "..." -Want 6 -Comments 2
param(
  [Parameter(Mandatory = $true)][string]$Industry,
  [string[]]$Accounts = @(),
  [Parameter(Mandatory = $true)][string]$Out,
  [int]$AutoDiscover = 0,
  [ValidateSet("web", "douyin")][string]$AutoVia = "douyin",
  [string]$City = "",
  [int]$MinFans = 500,
  [int]$MaxFans = 300000,
  [int]$MinScore = 45,
  [int]$Want = 6,
  [int]$Comments = 2,
  [string]$Notes = "",
  [string]$Py = "python"
)
$ErrorActionPreference = "Stop"
$S = "F:\cc\products\ai-legion-skills\skills\douyin-account-audit\scripts"
$work = Join-Path $Out "_采集"
New-Item -ItemType Directory -Force -Path $work | Out-Null

if ($Accounts.Count -eq 0) {
  if ($AutoDiscover -le 0) { throw "需要 -Accounts，或用 -AutoDiscover N 让 AI 自己上网找号" }
  $disc = Join-Path $Out "_发现"
  Write-Host "[discover] 按行业「$Industry」自动找号（路线 $AutoVia），目标 $AutoDiscover 个"
  $dargs = @("$S\dy_discover.py", "--industry", $Industry, "--limit", "$AutoDiscover",
    "--out", $disc, "--via", $AutoVia,
    "--min-fans", "$MinFans", "--max-fans", "$MaxFans", "--min-score", "$MinScore")
  if ($City -ne "") { $dargs += @("--city", $City) }
  if ($AutoVia -eq "douyin") { $dargs += @("--login-profile", "$env:USERPROFILE\.cache\douyin-audit\profile_login") }
  & $Py @dargs
  if ($LASTEXITCODE -ne 0) { throw "自动发现失败" }
  $j = Get-Content -LiteralPath (Join-Path $disc "discovered.json") -Raw | ConvertFrom-Json
  $Accounts = @($j.accounts | Sort-Object -Property follower -Descending | Select-Object -First $AutoDiscover | ForEach-Object { $_.profile_url })
  if ($Accounts.Count -eq 0) { throw "自动发现没有可用账号，可放宽 --min-fans 或换行业词" }
  Write-Host "DISCOVER: $disc\候选账号清单.md（$($Accounts.Count) 个）"
}

$dirs = @()
$i = 0
foreach ($link in $Accounts) {
  $i++
  $name = "acc$i"
  $dir = Join-Path $work $name
  Write-Host "[$i/$($Accounts.Count)] 采集 $link"
  & $Py "$S\dy_collect.py" $link --out $dir --want $Want --comments $Comments `
    --profile-dir "$env:USERPROFILE\.cache\douyin-audit\profile_ind$i"
  if ($LASTEXITCODE -ne 0) { throw "采集失败：$link" }
  & $Py "$S\dy_asr.py" "$dir\videos" "$dir\asr"
  if ($LASTEXITCODE -ne 0) { throw "转写失败：$link" }
  $dirs += $dir
}

$extra = @()
if ($Notes -ne "") { $extra += @("--append-notes", $Notes) }
& $Py "$S\dy_industry.py" --industry $Industry --accounts ($dirs -join ",") --out $Out --html @extra
if ($LASTEXITCODE -ne 0) { throw "行业聚合失败" }

$md = Get-ChildItem -LiteralPath $Out -Filter "$Industry*制作包.md" | Select-Object -First 1
Write-Host "REPORT: $($md.FullName)"

# so_backfill.ps1 —— 360 解封后补跑四线新题（121-160）
# 用法：powershell -File F:\cc\products\_dsh_home\worker\so_backfill.ps1
# 条件：先在任意浏览器把 360 的滑块过一次；本脚本不求解验证码、不换 UA、不绕。
# 节奏：桌面 UA 串行，每轮之间冷却 10 分钟；每线最多 6 轮，跑满 40 题即停。

$node = 'F:\cc\products\_dsh_home\tools\node-v22.23.2-win-x64\node.exe'
$work = 'F:\cc\products\_dsh_home\worker'
$out  = 'F:\cc\products\_dsh_home\out\geo_bench'
$log  = Join-Path $out ('so_backfill_' + (Get-Date -Format 'yyyyMMdd_HHmm') + '.log')

# 顺序：建站线 -> AI 线 -> 外贸线 -> 行业线（360 风险从低到高）
$targets = @(
    @{ q = 'questions_v2.md';        tag = 'v3';         line = 'line1' },
    @{ q = 'questions_line4.md';     tag = 'ai3';        line = 'line4' },
    @{ q = 'questions_line2.md';     tag = 'export3';    line = 'line2' },
    @{ q = 'questions_line3.md';     tag = 'industry3';  line = 'line3' }
)

function Get-Covered($tag) {
    $f = Join-Path $out ("results_so_" + $tag + ".jsonl")
    if (-not (Test-Path $f)) { return 0 }
    $n = 0
    foreach ($line in Get-Content $f -Encoding UTF8) {
        if (-not $line.Trim()) { continue }
        try {
            $o = $line | ConvertFrom-Json
            if ($o.n -ge 121 -and $o.count -gt 0) { $n++ }
        } catch { }
    }
    return $n
}

"START $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Out-File -FilePath $log -Encoding UTF8

foreach ($round in 1..6) {
    foreach ($t in $targets) {
        $done = Get-Covered $t.tag
        if ($done -ge 40) {
            ("SKIP " + $t.line + " 已满 " + $done) | Out-File -FilePath $log -Append -Encoding UTF8
            continue
        }
        ("ROUND " + $round + " " + $t.line + " 现有 " + $done + "/40") | Out-File -FilePath $log -Append -Encoding UTF8
        & $node (Join-Path $work 'geo_bench_so.js') (Join-Path $out $t.q) $t.tag 121 160 *>> $log
        $after = Get-Covered $t.tag
        ("RESULT " + $t.line + " " + $after + "/40") | Out-File -FilePath $log -Append -Encoding UTF8
        if ($after -lt $done + 2) {
            ("COOL 10min 因本轮无进展：" + $t.line) | Out-File -FilePath $log -Append -Encoding UTF8
        }
        Start-Sleep -Seconds 600
    }
    $all = 0
    foreach ($t in $targets) { $all += (Get-Covered $t.tag) }
    if ($all -ge 158) { "DONE 全部补满" | Out-File -FilePath $log -Append -Encoding UTF8; break }
}

"END $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Out-File -FilePath $log -Append -Encoding UTF8

$ErrorActionPreference = 'SilentlyContinue'
try {
  $r = Invoke-WebRequest -Uri 'http://127.0.0.1:9223/json/version' -TimeoutSec 5 -UseBasicParsing
  if ($r.StatusCode -eq 200) { exit 0 }
} catch { }

$e = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$prof = 'F:\cc\products\_dsh_home\secrets\edge_douyin_biz3'
$a = @("--user-data-dir=$prof", "--remote-debugging-port=9223", "--no-first-run", "--no-default-browser-check", "--window-size=1280,940", "https://www.douyin.com/chat")
Start-Process -FilePath $e -ArgumentList $a
Start-Sleep -Seconds 12
try { Invoke-WebRequest -Uri 'http://127.0.0.1:9223/json/version' -TimeoutSec 5 -UseBasicParsing | Out-Null } catch { }
exit 0

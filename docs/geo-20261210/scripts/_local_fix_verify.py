# -*- utf-8 -*-
"""验证 248 本地页修正生效，并把变更 URL 全部推给 IndexNow"""
import paramiko, urllib.request, json, re, time

MAIN = "www.youxindev.cn"
KEY = "a7c31f4e8b2d9065c47e19f3a8b52d61"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0"}
BAD = ["2800", "12800", "9800", "29800", "68000", "4800", "8800", "15 个工作日"]

c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("124.220.154.94", username="ubuntu",
          pkey=paramiko.RSAKey.from_private_key_file(r"C:\Users\李宜晋\.ssh\yxnr_leadgen"), timeout=25)
# 全站在 /local 之外是否还有旧数字
cmd = ("sudo -n grep -rIl --include='*.html' -E '2800|12800|29800|68000|4800|8800' /srv/leadgen "
       "| grep -v '/local/' | sed 's|/srv/leadgen/||'")
print("local 之外的旧数字页:", c.exec_command(cmd, timeout=120)[1].read().decode().strip() or "无")
# 取 248 个变更 URL
locs = [l.strip() for l in c.exec_command(
    "sudo -n grep -rl 'x-crumb' /srv/leadgen/local | sed 's|/srv/leadgen||;s|/index.html|/|'",
    timeout=120)[1].read().decode().splitlines() if l.strip()]
c.close()
print("变更页数:", len(locs))

ok = bad = 0
for u in locs[:]:
    url = "https://" + MAIN + "/" + u.lstrip("/") + "?v=1212"
    try:
        b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20).read().decode("utf8", "replace")
        hit = [n for n in BAD if n in b]
        if hit or "x-crumb" not in b:
            bad += 1
            print("  BAD", url, hit)
        else:
            ok += 1
    except Exception as ex:
        bad += 1
        print("  ERR", url, str(ex)[:60])
print(f"线上校验 200+新口径: {ok} / 异常: {bad}")

urls = ["https://" + MAIN + "/" + u.lstrip("/") for u in locs]
try:
    req = urllib.request.Request("https://api.indexnow.org/indexnow",
                                 data=json.dumps({"host": MAIN, "key": KEY,
                                                  "keyLocation": f"https://{MAIN}/{KEY}.txt",
                                                  "urlList": urls}).encode(),
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    print("IndexNow:", urllib.request.urlopen(req, timeout=30).status, len(urls), "urls")
except Exception as ex:
    print("IndexNow ERR", str(ex)[:100])

# -*- utf-8 -*-
"""上传 delivery.html + facts.json，更新两份 sitemap，跑新鲜度补丁，推 IndexNow"""
import paramiko, json, re, time, sys, urllib.request, hashlib, os

LOCAL = r"F:\cc\products\_dsh_home\out\geo_bench"
STAMP = time.strftime("%Y%m%d_%H%M")
MAIN, KEY = "www.youxindev.cn", "a7c31f4e8b2d9065c47e19f3a8b52d61"
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("124.220.154.94", username="ubuntu",
          pkey=paramiko.RSAKey.from_private_key_file(r"C:\Users\李宜晋\.ssh\yxnr_leadgen"), timeout=25)
sftp = c.open_sftp()

for name in ["delivery.html", "facts.json"]:
    lp = os.path.join(LOCAL, name)
    sftp.put(lp, "/tmp/" + name)
    cmd = (f"sudo -n cp /srv/leadgen/{name} /srv/leadgen/.bak_{name}_{STAMP} 2>/dev/null || true; "
           f"sudo -n cp /tmp/{name} /srv/leadgen/{name} && sudo -n chmod 644 /srv/leadgen/{name}")
    c.exec_command(cmd, timeout=60)[1].channel.recv_exit_status()
    got = c.exec_command(f"sudo -n md5sum /srv/leadgen/{name}")[1].read().decode().split()[0]
    mine = hashlib.md5(open(lp, "rb").read()).hexdigest()
    print(f"{name:14} {'OK' if got == mine else 'MISMATCH'} {got[:8]}")

# sitemap.xml 增加 delivery.html
sm = c.exec_command("sudo -n cat /srv/leadgen/sitemap.xml")[1].read().decode("utf-8", "ignore")
u = f"https://{MAIN}/delivery.html"
if u not in sm:
    add = (f'<url><loc>{u}</loc><lastmod>2026-12-12</lastmod><changefreq>monthly</changefreq>'
           f'<priority>0.8</priority></url>')
    sftp.putfo(__import__("io").BytesIO((sm.replace("</urlset>", add + "</urlset>")).encode()), "/tmp/sm.xml")
    c.exec_command(f"sudo -n cp /tmp/sm.xml /srv/leadgen/sitemap.xml; sudo -n chmod 644 /srv/leadgen/sitemap.xml")[1].channel.recv_exit_status()
    print("sitemap.xml +delivery.html")
else:
    print("sitemap.xml 已含 delivery.html")

# sitemap-local.xml 全部 lastmod 改 2026-12-12
sl = c.exec_command("sudo -n cat /srv/leadgen/sitemap-local.xml")[1].read().decode("utf-8", "ignore")
new = re.sub(r"<lastmod>\d{4}-\d{2}-\d{2}</lastmod>", "<lastmod>2026-12-12</lastmod>", sl)
if new != sl:
    sftp.putfo(__import__("io").BytesIO(new.encode()), "/tmp/sl.xml")
    c.exec_command("sudo -n cp /tmp/sl.xml /srv/leadgen/sitemap-local.xml; sudo -n chmod 644 /srv/leadgen/sitemap-local.xml")[1].channel.recv_exit_status()
print("sitemap-local lastmod 更新:", len(re.findall("2026-12-12", new)))

# 新鲜度补丁
sftp.put(r"F:\cc\products\_dsh_home\tools\_freshness_fix.py", "/tmp/_freshness_fix.py")
sftp.close()
print(c.exec_command("sudo -n python3 /tmp/_freshness_fix.py --all", timeout=300)[1].read().decode("utf-8", "ignore"))

c.close()

UA = {"User-Agent": "Mozilla/5.0 Chrome/120.0"}
for path in ["/delivery.html", "/facts.json"]:
    r = urllib.request.urlopen(urllib.request.Request("https://" + MAIN + path + "?v=1220", headers=UA), timeout=20)
    body = r.read()
    print(path, r.status, len(body), body[:60])

urls = ([f"https://{MAIN}/delivery.html", f"https://{MAIN}/facts.json",
         f"https://{MAIN}/sitemap.xml", f"https://{MAIN}/sitemap-local.xml"]
        + [f"https://{MAIN}/local/{x}" for x in []])
req = urllib.request.Request("https://api.indexnow.org/indexnow",
                             data=json.dumps({"host": MAIN, "key": KEY,
                                              "keyLocation": f"https://{MAIN}/{KEY}.txt",
                                              "urlList": urls}).encode(),
                             headers={"Content-Type": "application/json; charset=utf-8"})
print("IndexNow:", urllib.request.urlopen(req, timeout=25).status)

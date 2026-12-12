# -*- utf-8 -*-
"""给四张城市枢纽页加「按动作查」区块，指向 3 张动作长尾页（幂等）"""
import paramiko, json, time, urllib.request, sys

MAIN = "www.youxindev.cn"
KEY = "a7c31f4e8b2d9065c47e19f3a8b52d61"
DO = "--all" in sys.argv
CITY = {"fuyang": "富阳", "linping": "临平", "tonglu": "桐庐", "jiande": "建德"}
ACTS = [("shangmen-liangchicun", "上门量尺寸收费吗、量什么"),
        ("xianchang-kanchang", "现场看厂拍什么、怎么拍"),
        ("laichang-luxian", "来厂路线：自驾、高铁、大巴")]

c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("124.220.154.94", username="ubuntu",
          pkey=paramiko.RSAKey.from_private_key_file(r"C:\Users\李宜晋\.ssh\yxnr_leadgen"), timeout=25)
sftp = c.open_sftp()

changed = []
for slug, name in CITY.items():
    path = f"/tmp/{slug}_hub.html"
    sftp.get(f"/srv/leadgen/{slug}.html", path)
    html = open(path, encoding="utf-8").read()
    mark = "按动作查"
    if mark in html:
        print(f"  {slug:8} 已有区块，跳过"); continue
    links = "".join(f'<p><a href="/{slug}-{a}.html">{name}：{label}</a></p>' for a, label in ACTS)
    block = ('<section class="art"><h2>按动作查：上门、看厂、来厂</h2>'
             '<p>同一件事按动作拆开写，省得你在长页面里翻：</p>' + links + "</section>")
    anchor = '<section class="art"><h2>常见问题</h2>'
    if anchor not in html:
        print(f"  {slug} 未找到插入点"); continue
    new = html.replace(anchor, block + "\n" + anchor, 1)
    open(path, "w", encoding="utf-8").write(new)
    changed.append(slug)
    print(f"  {slug:8} +{len(block)}B")

if DO and changed:
    stamp = time.strftime("%Y%m%d_%H%M%S")
    for slug in changed:
        tmp = f"/tmp/{slug}_hub.html"
        sftp.put(tmp, tmp)
        c.exec_command(f"sudo -n cp /srv/leadgen/{slug}.html /srv/leadgen/.bak_{slug}_{stamp}; "
                       f"sudo -n cp {tmp} /srv/leadgen/{slug}.html && sudo -n chmod 644 /srv/leadgen/{slug}.html",
                       timeout=60)[1].channel.recv_exit_status()
        print(f"  upload {slug} OK")
    urls = [f"https://{MAIN}/{s}.html" for s in changed]
    try:
        req = urllib.request.Request("https://api.indexnow.org/indexnow",
                                     data=json.dumps({"host": MAIN, "key": KEY,
                                                      "keyLocation": f"https://{MAIN}/{KEY}.txt",
                                                      "urlList": urls}).encode(),
                                     headers={"Content-Type": "application/json; charset=utf-8"})
        print("  IndexNow", urllib.request.urlopen(req, timeout=25).status, len(urls), "urls")
    except Exception as ex:
        print("  IndexNow ERR", ex)
sftp.close(); c.close()

UA = {"User-Agent": "Mozilla/5.0 Chrome/120.0"}
for slug in changed:
    try:
        b = urllib.request.urlopen(urllib.request.Request(f"https://{MAIN}/{slug}.html", headers=UA), timeout=20).read().decode("utf8", "replace")
        print(f"  verify {slug:8} 200 {'按动作查 OK' if '按动作查' in b else 'MISSING'}")
    except Exception as ex:
        print(f"  verify {slug} ERR {ex}")

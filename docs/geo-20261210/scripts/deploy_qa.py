# -*- utf-8 -*-
"""把 qa.html 低调植入三站：不出现在任何导航/页脚，只进 sitemap 让爬虫收录"""
import paramiko, hashlib, time, urllib.request, re

LOCAL = r"F:\cc\products\_dsh_home\out\geo_bench\qa.html"
NAME = "qa.html"

def local_for(host):
    src = open(LOCAL, encoding='utf-8').read()
    src = src.replace('https://www.youxinshop.com/qa.html', f'https://{host}/qa.html')
    p = rf"F:\cc\products\_dsh_home\out\geo_bench\qa_{host}.html"
    open(p, 'w', encoding='utf-8').write(src)
    return p
stamp = time.strftime("%Y%m%d_%H%M%S")

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        h.update(f.read())
    return h.hexdigest()

print("local md5", md5(LOCAL))

def sitemap_patch(ssh, path, host, stamp):
    r = ssh.exec_command(f"test -f {path}/sitemap.xml && echo yes || echo no")
    has = r[1].read().decode().strip()
    if has != "yes":
        print(host, "sitemap 不存在，跳过")
        return
    cat = ssh.exec_command(f"cat {path}/sitemap.xml")[1].read().decode('utf8', 'replace')
    if 'qa.html' in cat:
        print(host, "sitemap 已含 qa.html")
        return
    ssh.exec_command(f"cp {path}/sitemap.xml {path}/sitemap.xml.bak_{stamp}")
    new = re.sub(r'</urlset>', f'<url><loc>https://{host}/qa.html</loc><lastmod>{time.strftime("%Y-%m-%d")}</lastmod><changefreq>monthly</changefreq><priority>0.2</priority></url></urlset>', cat)
    sftp = ssh.open_sftp()
    tmp = f"/tmp/sm_{host}.xml"
    open_utf8(tmp, new)
    sftp.put(tmp, f"{path}/sitemap.xml")
    sftp.close()
    print(host, "sitemap 追加 qa.html")

def open_utf8(path, text):
    f = open(path, 'w', encoding='utf-8'); f.write(text); f.close(); return path

# --- HK: youxindev.site
HK = "191.124.166.99"
k = paramiko.Ed25519Key.from_private_key_file(r"F:\cc\products\_dsh_home\secrets\hk_root_ed25519")
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HK, username="root", pkey=k, timeout=25)
s = c.open_sftp(); s.put(local_for("youxindev.site"), "/tmp/qa.html"); s.close()
c.exec_command(f"cp -a /srv/root-site/{NAME} /srv/root-site/_bak_{NAME}_{stamp} 2>/dev/null || true")
o = c.exec_command(f"cp /tmp/qa.html /srv/root-site/{NAME} && chown 1234:1234 /srv/root-site/{NAME} && chmod 644 /srv/root-site/{NAME} && md5sum /srv/root-site/{NAME}")[1]
print("HK put", o.read().decode().strip())
sitemap_patch(c, "/srv/root-site", "youxindev.site", stamp)
c.close()

# --- 国内: shop.youxindev.cn / www.youxindev.cn
D = "124.220.154.94"
c2 = paramiko.SSHClient(); c2.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c2.connect(D, username="ubuntu", password="admin888.", timeout=25)
s = c2.open_sftp(); s.put(local_for("shop.youxindev.cn"), "/tmp/qa_g.html"); s.close()
for path, host in (("/srv/waimao", "shop.youxindev.cn"), ("/srv/leadgen", "www.youxindev.cn")):
    c2.exec_command(f"mkdir -p {path}/backup && cp -a {path}/{NAME} {path}/backup/{NAME}.bak_{stamp} 2>/dev/null || true")
    s = c2.open_sftp(); s.put(local_for(host), f"/tmp/qa_{host}.html"); s.close()
    o = c2.exec_command(f"sudo -n cp /tmp/qa_{host}.html {path}/{NAME} && sudo -n chmod 644 {path}/{NAME} && md5sum {path}/{NAME}")[1]
    print("DOM put", path, o.read().decode().strip())
    sitemap_patch(c2, path, host, stamp)
c2.close()

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
for u in ("https://youxindev.site/qa.html", "https://shop.youxindev.cn/qa.html", "https://www.youxindev.cn/qa.html"):
    try:
        req = urllib.request.Request(u + "?v=" + stamp, headers={"User-Agent": UA})
        r = urllib.request.urlopen(req, timeout=20)
        body = r.read().decode('utf8', 'replace')
        print(u, r.status, 'FAQPage=', '"FAQPage"' in body, 'len', len(body), 'md5', hashlib.md5(body.encode()).hexdigest()[:8])
    except Exception as ex:
        print(u, "ERR", ex)

# -*- utf-8 -*-
"""把 6 个主题页 + 目录页丢上三站（站内零入口，只给爬虫），补 sitemap，提交 IndexNow"""
import paramiko, hashlib, urllib.request, json, re, time, os, sys

DO_UPLOAD = ('all' in sys.argv)

OUT = r"F:\cc\products\_dsh_home\out\geo_bench"
LOCAL = r"F:\cc\products\_dsh_home\worker\ll.txt"
FILES = ["qa.html", "qa-local-price.html", "qa-industry-params.html",
         "qa-cert-capacity.html", "qa-small-trade.html", "qa-ai-budget.html", "qa-ai-scene.html"]
stamp = time.strftime("%Y%m%d_%H%M%S")
KEY = 'a7c31f4e8b2d9065c47e19f3a8b52d61'


def local_for(host, name):
    src = open(os.path.join(OUT, name), encoding='utf-8').read()
    if 'qa.html' == name and '<h1>按主题查' not in src:
        raise SystemExit('qa.html 不是目录页，停止')
    src = src.replace('https://__CANON_HOST__/', f'https://{host}/')
    p = os.path.join(OUT, f"_{host}_{name}")
    open(p, 'w', encoding='utf-8').write(src)
    return p


def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def sitemap_add(ssh, path, host, sud=''):
    cat = ssh.exec_command(f"cat {path}/sitemap.xml 2>/dev/null || echo NONE")[1].read().decode('utf8', 'replace')
    if cat.strip() == 'NONE':
        print(host, '无 sitemap，跳过'); return
    add = []
    for f in FILES:
        if f"/{f}<" not in cat and f"/{f}</loc>" not in cat:
            add.append(f'<url><loc>https://{host}/{f}</loc><lastmod>{time.strftime("%Y-%m-%d")}'
                       f'</lastmod><changefreq>monthly</changefreq><priority>0.3</priority></url>')
    if not add:
        print(host, 'sitemap 已齐'); return
    new = re.sub(r'</urlset>', ''.join(add) + '</urlset>', cat)
    ssh.exec_command(f"{sud} cp {path}/sitemap.xml {path}/sitemap.xml.bak_{stamp} 2>/dev/null || true")
    tmp = f"/tmp/sm_{host}_{stamp}.xml"
    open(tmp, 'w', encoding='utf-8').write(new)
    sftp = ssh.open_sftp(); sftp.put(tmp, tmp); sftp.close()
    ssh.exec_command(f"{sud} cp {tmp} {path}/sitemap.xml && {sud} chmod 644 {path}/sitemap.xml")
    print(host, 'sitemap +', len(add))


HK = paramiko.SSHClient(); HK.set_missing_host_key_policy(paramiko.AutoAddPolicy())
HK.connect('191.124.166.99', username='root',
           pkey=paramiko.Ed25519Key.from_private_key_file(r"F:\cc\products\_dsh_home\secrets\hk_root_ed25519"), timeout=25)
DOM = paramiko.SSHClient(); DOM.set_missing_host_key_policy(paramiko.AutoAddPolicy())
DOM.connect('124.220.154.94', username='ubuntu', password='admin888.', timeout=25)

SITES = [(HK, '/srv/root-site', 'youxindev.site', ''),
         (DOM, '/srv/waimao', 'shop.youxindev.cn', 'sudo -n'),
         (DOM, '/srv/leadgen', 'www.youxindev.cn', 'sudo -n')]

for ssh, path, host, sud in SITES:
    if DO_UPLOAD:
        sftp = ssh.open_sftp()
        for f in FILES:
            lp = local_for(host, f)
            remote_tmp = f"/tmp/{host}_{f}"
            sftp.put(lp, remote_tmp)
            ssh.exec_command(f"{sud} cp {path}/{f} {path}/.bak_{f}_{stamp} 2>/dev/null || true")
            ssh.exec_command(f"{sud} cp {remote_tmp} {path}/{f} && {sud} chmod 644 {path}/{f}")
            got = ssh.exec_command(f"md5sum {path}/{f}")[1].read().decode().split()[0]
            ok = 'OK' if got == md5(lp) else 'MISMATCH'
            print(host, f, ok, got[:8])
        sftp.close()
    sitemap_add(ssh, path, host, sud)

print('--- llms.txt 现状 ---')
print(HK.exec_command("head -40 /srv/root-site/llms.txt 2>/dev/null || echo NOFILE")[1].read().decode('utf8', 'replace')[:900])

HK.close(); DOM.close()

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
for host in ('youxindev.site', 'shop.youxindev.cn', 'www.youxindev.cn'):
    payload = {'host': host, 'key': KEY, 'keyLocation': f'https://{host}/{KEY}.txt',
               'urlList': [f'https://{host}/{f}' for f in FILES]}
    try:
        req = urllib.request.Request('https://api.indexnow.org/indexnow', data=json.dumps(payload).encode(),
                                     headers={'Content-Type': 'application/json; charset=utf-8',
                                              'User-Agent': 'GEO-IndexNow/1.0'})
        print(host, 'indexnow', urllib.request.urlopen(req, timeout=20).status, len(payload['urlList']), 'urls')
    except Exception as ex:
        print(host, 'indexnow ERR', ex)

print('--- 线上校验 ---')
for host in ('youxindev.site', 'shop.youxindev.cn', 'www.youxindev.cn'):
    for f in FILES:
        u = f'https://{host}/{f}?v={stamp}'
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=20)
            b = r.read().decode('utf8', 'replace')
            print(f"{host}/{f}", r.status, len(b), 'canon_self=', f'rel="canonical" href="https://{host}/{f}"' in b,
                  'FAQ=', '"FAQPage"' in b)
        except Exception as ex:
            print(host, f, 'ERR', str(ex)[:60])

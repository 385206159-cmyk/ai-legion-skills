# -*- utf-8 -*-
"""IndexNow：把 qa.html 推给 Bing / Yandex 等，并校验 sitemap 是否合法"""
import paramiko, hashlib, urllib.request, json, xml.etree.ElementTree as ET, os

KEY = 'a7c31f4e8b2d9065c47e19f3a8b52d61'
LOCAL_KEY = r'F:\cc\products\_dsh_home\out\geo_bench\indexnow_key.txt'
open(LOCAL_KEY, 'w', encoding='utf-8').write(KEY)

SITES = [("191.124.166.99", 'root', '/srv/root-site', 'youxindev.site'),
         ("124.220.154.94", 'ubuntu', '/srv/waimao', 'shop.youxindev.cn'),
         ("124.220.154.94", 'ubuntu', '/srv/leadgen', 'www.youxindev.cn')]

k = paramiko.Ed25519Key.from_private_key_file(r"F:\cc\products\_dsh_home\secrets\hk_root_ed25519")
hk = paramiko.SSHClient(); hk.set_missing_host_key_policy(paramiko.AutoAddPolicy())
hk.connect('191.124.166.99', username='root', pkey=k, timeout=25)
s = hk.open_sftp(); s.put(LOCAL_KEY, f'/tmp/{KEY}.txt'); s.close()
hk.exec_command(f"cp /tmp/{KEY}.txt /srv/root-site/{KEY}.txt && chown 1234:1234 /srv/root-site/{KEY}.txt && chmod 644 /srv/root-site/{KEY}.txt")
print('key file HK ok')

dom = paramiko.SSHClient(); dom.set_missing_host_key_policy(paramiko.AutoAddPolicy())
dom.connect('124.220.154.94', username='ubuntu', password='admin888.', timeout=25)
s = dom.open_sftp(); s.put(LOCAL_KEY, f'/tmp/{KEY}.txt'); s.close()
for p in ('/srv/waimao', '/srv/leadgen'):
    dom.exec_command(f"sudo -n cp /tmp/{KEY}.txt {p}/{KEY}.txt && sudo -n chmod 644 {p}/{KEY}.txt")
print('key file DOM ok')

# sitemap 合法性
for path, host in (('/srv/root-site', 'youxindev.site'), ('/srv/waimao', 'shop.youxindev.cn'), ('/srv/leadgen', 'www.youxindev.cn')):
    r = hk if path == '/srv/root-site' else dom
    xmlb = r.exec_command(f"cat {path}/sitemap.xml 2>/dev/null || echo MISSING")[1].read()
    for b in [xmlb]:
        try:
            root = ET.fromstring(b.decode('utf-8'))
            urls = [e.text for e in root.iter() if e.tag.endswith('loc')]
            print(host, 'sitemap urls', len(urls), 'qa=', any('qa.html' in (u or '') for u in urls))
        except Exception as ex:
            print(host, 'sitemap 解析失败', str(ex)[:60])

hk.close(); dom.close()

UA = 'Mozilla/5.0 (compatible; GEO-IndexNow/1.0)'
for host in ('youxindev.site', 'shop.youxindev.cn', 'www.youxindev.cn'):
    kf = f'https://{host}/{KEY}.txt'
    try:
        r = urllib.request.urlopen(urllib.request.Request(kf, headers={'User-Agent': UA}), timeout=15)
        print(host, 'keyfile', r.status, r.read().decode().strip()[:32])
    except Exception as ex:
        print(host, 'keyfile ERR', ex)
    payload = {'host': host, 'key': KEY, 'keyLocation': kf,
               'urlList': [f'https://{host}/qa.html']}
    try:
        req = urllib.request.Request('https://api.indexnow.org/indexnow',
                                     data=json.dumps(payload).encode(),
                                     headers={'Content-Type': 'application/json; charset=utf-8', 'User-Agent': UA})
        resp = urllib.request.urlopen(req, timeout=20)
        print(host, 'indexnow', resp.status)
    except Exception as ex:
        print(host, 'indexnow ERR', ex)

# -*- utf-8 -*-
"""sitemap 合法性 + 三站 sitemap 条数 + 截图（hub / 一页正文）"""
import paramiko, xml.etree.ElementTree as ET, subprocess, os

HK = paramiko.SSHClient(); HK.set_missing_host_key_policy(paramiko.AutoAddPolicy())
HK.connect('191.124.166.99', username='root', pkey=paramiko.Ed25519Key.from_private_key_file(
    r"F:\cc\products\_dsh_home\secrets\hk_root_ed25519"), timeout=25)
DOM = paramiko.SSHClient(); DOM.set_missing_host_key_policy(paramiko.AutoAddPolicy())
DOM.connect('124.220.154.94', username='ubuntu', password='admin888.', timeout=25)

for ssh, path, host in ((HK, '/srv/root-site', 'youxindev.site'),
                        (DOM, '/srv/waimao', 'shop.youxindev.cn'),
                        (DOM, '/srv/leadgen', 'www.youxindev.cn')):
    x = ssh.exec_command(f"cat {path}/sitemap.xml")[1].read().decode('utf-8', 'replace')
    try:
        root = ET.fromstring(x)
        urls = [e.text for e in root.iter() if e.tag.endswith('loc')]
        qa = [u for u in urls if '/qa' in (u or '')]
        print(host, 'XML OK, urls', len(urls), 'qa pages', len(qa))
    except Exception as ex:
        print(host, 'XML FAIL', str(ex)[:80])
    r = ssh.exec_command(f"grep -c 'qa.html' {path}/robots.txt; grep -c 'Sitemap' {path}/robots.txt")[1].read().decode().split()
    print('  robots qa-ref', r[0], 'sitemap-line', r[1])

HK.close(); DOM.close()

# 截图
JS = r"""
const { chromium } = require('playwright-core');
(async () => {
  const b = await chromium.connectOverCDP('http://127.0.0.1:9223');
  const ctx = b.contexts()[0];
  const pg = await ctx.newPage();
  await pg.setViewportSize({ width: 1000, height: 1250 });
  const shots = [['https://youxindev.site/qa.html?v=sm1','F:\\cc\\products\\_dsh_home\\out\\geo_bench\\qasplit_hub.png'],
                 ['https://youxindev.site/qa-small-trade.html?v=sm1','F:\\cc\\products\\_dsh_home\\out\\geo_bench\\qasplit_page.png']];
  for (const [u, p] of shots) {
    await pg.goto(u, { waitUntil: 'networkidle', timeout: 40000 });
    await pg.waitForTimeout(600);
    await pg.screenshot({ path: p, fullPage: false });
    console.log('shot', p);
  }
  await pg.close(); await b.close();
})();
"""
p = r"F:\cc\products\_dsh_home\worker\tmp_shot.js"
open(p, 'w', encoding='utf-8').write(JS)
r = subprocess.run([r"F:\cc\products\_dsh_home\tools\node-v22.23.2-win-x64\node.exe", p],
                   capture_output=True, text=True, encoding='utf-8')
print(r.stdout, r.stderr[:600])
os.remove(p)

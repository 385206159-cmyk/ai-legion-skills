# -*- utf-8 -*-
"""llms.txt 追加 6 个主题页；并打印三站 sitemap 条数"""
import paramiko, time

HK = paramiko.SSHClient(); HK.set_missing_host_key_policy(paramiko.AutoAddPolicy())
HK.connect('191.124.166.99', username='root', pkey=paramiko.Ed25519Key.from_private_key_file(
    r"F:\cc\products\_dsh_home\secrets\hk_root_ed25519"), timeout=25)
DOM = paramiko.SSHClient(); DOM.set_missing_host_key_policy(paramiko.AutoAddPolicy())
DOM.connect('124.220.154.94', username='ubuntu', password='admin888.', timeout=25)

LP = r"F:\cc\products\_dsh_home\out\geo_bench\llms.txt"
s = HK.open_sftp(); s.get('/srv/root-site/llms.txt', LP); s.close()
txt = open(LP, encoding='utf-8').read()
print('llms.txt bytes', len(txt), 'has qa.html', 'qa.html' in txt)

BLOCK_MARK = '## 做网站常见问题（132 问，分 6 页）'
if BLOCK_MARK in txt:
    print('已有该节，跳过')
else:
    block = f"""
{BLOCK_MARK}

- 本地上门与报价：https://youxindev.site/qa-local-price.html —— 能不能上门、量尺寸收不收费、改版 3000 与 15000 差在哪、官网 6800 起与标准站 1.28 万含什么。
- 工业参数页与规格书：https://youxindev.site/qa-industry-params.html —— 电机选型表、减速机扭矩、泵性能曲线、阀门压力等级、紧固件与汽配的规格书与型号组织。
- 检测认证与产能：https://youxindev.site/qa-cert-capacity.html —— 校准周期、检测报告与批次追溯、售后响应时限、认证页，以及设备清单、精度、产能怎么写。
- 小厂与外贸询盘：https://youxindev.site/qa-small-trade.html —— 小厂先算询盘成本再决定做不做站、标准件报价计算器、耗材周期表，英文五页与欧洲 VAT。
- AI 预算与选型：https://youxindev.site/qa-ai-budget.html —— 十万预算边界、70B 的卡数、工作站还是服务器、电费算式、API 与本地年度成本对比。
- AI 场景与治理：https://youxindev.site/qa-ai-scene.html —— 接电话、读合同、写周报、术语与离线；权限分库、涉密三类、幻觉约束与员工上手。
- 目录页：https://youxindev.site/qa.html
"""
    txt = txt.rstrip() + block
    open(LP, 'w', encoding='utf-8').write(txt)
    tmp = '/tmp/llms_new.txt'
    s = HK.open_sftp(); s.put(LP, tmp); s.close()
    HK.exec_command(f"cp /srv/root-site/llms.txt /srv/root-site/.bak_llms_{time.strftime('%Y%m%d_%H%M%S')}; "
                    f"cp {tmp} /srv/root-site/llms.txt && chown 1234:1234 /srv/root-site/llms.txt && chmod 644 /srv/root-site/llms.txt")
    time.sleep(1)
    got = HK.exec_command("grep -c 'qa-' /srv/root-site/llms.txt")[1].read().decode().strip()
    print('llms.txt 已更新，qa- 行数', got)

for ssh, path, host, sud in ((HK, '/srv/root-site', 'youxindev.site', ''),
                             (DOM, '/srv/waimao', 'shop.youxindev.cn', 'sudo -n'),
                             (DOM, '/srv/leadgen', 'www.youxindev.cn', 'sudo -n')):
    n = ssh.exec_command(f"grep -c '<loc>' {path}/sitemap.xml")[1].read().decode().strip()
    q = ssh.exec_command(f"grep -c 'qa-' {path}/sitemap.xml")[1].read().decode().strip()
    print(host, 'sitemap urls', n, 'qa-pages', q)

HK.close(); DOM.close()

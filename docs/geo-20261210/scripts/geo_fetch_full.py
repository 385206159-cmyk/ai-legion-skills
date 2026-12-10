# -*- utf-8 -*-
"""从港机备份取回 13 篇合体页，作为拆分源（避免本地被 hub 覆盖后丢正文）"""
import paramiko
HK = '191.124.166.99'
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HK, username='root', pkey=paramiko.Ed25519Key.from_private_key_file(
    r"F:\cc\products\_dsh_home\secrets\hk_root_ed25519"), timeout=25)
out = c.exec_command("ls -l /srv/root-site/.bak_qa.html_* | awk '{print $5, $9}'")[1].read().decode()
print(out)
best = None
for line in out.strip().splitlines():
    size, path = line.split()[:2]
    if best is None or int(size) > best[0]:
        best = (int(size), path)
print('pick', best)
s = c.open_sftp(); s.get(best[1], r"F:\cc\products\_dsh_home\out\geo_bench\qa_full_13.html"); s.close()
c.close()
print('saved qa_full_13.html', best[0], 'bytes')

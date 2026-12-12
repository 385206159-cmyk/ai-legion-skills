# -*- utf-8 -*-
"""GEO 去重：三站同文 → 主站承载全量，另两站 canonical 收敛到主站 + 主站首页补内链入口。

用法：
  python geo_dedupe.py            # 只做本地变换与打印，不上传
  python geo_dedupe.py --all      # 真上传 + 备份 + md5 校验 + IndexNow
"""
import os, sys, time, hashlib, json, re, urllib.request, io

OUT = r"F:\cc\products\_dsh_home\out\geo_bench"
MAIN = "www.youxindev.cn"
SECONDARY = [("shop.youxindev.cn", "dom"), ("youxindev.site", "hk")]
FILES = ["qa.html", "qa-local-price.html", "qa-industry-params.html",
         "qa-cert-capacity.html", "qa-small-trade.html", "qa-ai-budget.html", "qa-ai-scene.html"]
KEY_SITE = "a7c31f4e8b2d9065c47e19f3a8b52d61"
DO = "--all" in sys.argv
STAMP = time.strftime("%Y%m%d_%H%M%S")

FOOT_NOTE = ('<b>完整问答合集（132 问）在主站：</b>'
             '<a href="https://www.youxindev.cn/qa.html">www.youxindev.cn/qa.html</a><br>')


def sight(html):
    """正文里 `/xxx` 的反引号是 markdown 残留，页面上会裸露，直接去掉。"""
    return re.sub(r"`([^`\n]+)`", r"\1", html)


def build_main(name):
    src = sight(open(os.path.join(OUT, name), encoding="utf-8").read())
    src = src.replace("https://__CANON_HOST__/", f"https://{MAIN}/")
    p = os.path.join(OUT, f"_main_{name}")
    open(p, "w", encoding="utf-8").write(src)
    return p


def build_secondary(host, name):
    src = sight(open(os.path.join(OUT, name), encoding="utf-8").read())
    # canonical / breadcrumb / 绝对内链 统一指向主站
    src = src.replace("https://__CANON_HOST__/", f"https://{MAIN}/")
    src = src.replace('href="/qa', f'href="https://{MAIN}/qa')
    # 页脚加一条指向主站全量合集的显式链接
    if '<div class="foot">' in src:
        src = src.replace('<div class="foot">', '<div class="foot">' + FOOT_NOTE, 1)
    p = os.path.join(OUT, f"_dedup_{host}_{name}")
    open(p, "w", encoding="utf-8").write(src)
    return p


def md5(path):
    return hashlib.md5(open(path, "rb").read()).hexdigest()


def mk_dom():
    import paramiko
    c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect("124.220.154.94", username="ubuntu",
              pkey=paramiko.RSAKey.from_private_key_file(r"C:\Users\李宜晋\.ssh\yxnr_leadgen"), timeout=25)
    return c


def mk_hk():
    import paramiko
    c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect("191.124.166.99", username="root",
              pkey=paramiko.Ed25519Key.from_private_key_file(r"F:\cc\products\_dsh_home\secrets\hk_root_ed25519"), timeout=25)
    return c


def push(ssh, remote_dir, name, local, sud=""):
    sftp = ssh.open_sftp()
    tmp = f"/tmp/geo_{name}"
    sftp.put(local, tmp); sftp.close()
    cmd = (f"{sud} cp {remote_dir}/{name} {remote_dir}/.bak_{name}_{STAMP} 2>/dev/null || true; "
           f"{sud} cp {tmp} {remote_dir}/{name} && {sud} chmod 644 {remote_dir}/{name}")
    i, o, e = ssh.exec_command(cmd, timeout=60)
    rc = o.channel.recv_exit_status()
    got = ssh.exec_command(f"{sud} md5sum {remote_dir}/{name}")[1].read().decode().split()[0]
    return rc, got


def main():
    print("== 1. 生成本地文件 ==")
    patched = []
    mains = []
    for f in FILES:
        mains.append((f, build_main(f)))
    for host, _ in SECONDARY:
        for f in FILES:
            p = build_secondary(host, f)
            patched.append((host, f, p))
            print(f"  {host:22} {f:26} {os.path.getsize(p):>6} bytes")

    # 主站首页补内链
    local_index = os.path.join(OUT, "_dedup_main_index.html")
    if DO:
        dom = mk_dom()
        sftp = dom.open_sftp()
        sftp.get("/srv/leadgen/index.html", local_index)
        sftp.close()
        dom.close()
    if os.path.exists(local_index):
        html = open(local_index, encoding="utf-8").read()
        anchor = '<a href="/#industries">全部行业样板</a></p>'
        if '/qa.html' in html:
            print("  主站首页已含 /qa.html 链接，跳过改写")
        elif anchor in html:
            html = html.replace(anchor, '<a href="/#industries">全部行业样板</a><a href="/qa.html">常见问题</a></p>', 1)
            open(local_index, "w", encoding="utf-8").write(html)
            print("  主站首页已插入 footer 内链：常见问题 → /qa.html")
        else:
            print("  !! 未找到 footer 锚点，主站首页不改；需人工确认")

    if not DO:
        print("\n[dry] 未上传。加 --all 执行。")
        return 0

    print("== 2. 上传主站 7 页（canonical 自指主站）==")
    dom = mk_dom(); hk = mk_hk()
    fails = []
    for f, p in mains:
        rc, got = push(dom, "/srv/leadgen", f, p, "sudo -n")
        ok = got == md5(p)
        print(f"  {MAIN:22} {f:26} {'OK' if ok else 'MISMATCH'} {got[:8]}")
        if not ok:
            fails.append((MAIN, f))

    print("== 2b. 上传 shop / site（canonical 收敛到主站）==")
    targets = {"shop.youxindev.cn": (dom, "/srv/waimao", "sudo -n"),
               "youxindev.site": (hk, "/srv/root-site", "")}
    for host, f, p in patched:
        ssh, rd, sud = targets[host]
        rc, got = push(ssh, rd, f, p, sud)
        ok = got == md5(p)
        print(f"  {host:22} {f:26} {'OK' if ok else 'MISMATCH'} {got[:8]} rc={rc}")
        if not ok:
            fails.append((host, f))

    print("== 3. 上传主站首页（若有改动）==")
    idx_remote = "/srv/leadgen/index.html"
    got = dom.exec_command(f"sudo -n md5sum {idx_remote}")[1].read().decode().split()[0]
    if os.path.exists(local_index) and got != md5(local_index):
        rc, got2 = push(dom, "/srv/leadgen", "index.html", local_index, "sudo -n")
        print("  index.html", "OK" if got2 == md5(local_index) else "MISMATCH", got2[:8])
    else:
        print("  index.html 无需变更")

    print("== 4. IndexNow ==")
    urls_main = [f"https://{MAIN}/{f}" for f in FILES] + [f"https://{MAIN}/"]
    payload = {"host": MAIN, "key": KEY_SITE,
               "keyLocation": f"https://{MAIN}/{KEY_SITE}.txt", "urlList": urls_main}
    try:
        req = urllib.request.Request("https://api.indexnow.org/indexnow",
                                     data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json; charset=utf-8"})
        print("  main", urllib.request.urlopen(req, timeout=25).status, len(urls_main), "urls")
    except Exception as ex:
        print("  main ERR", ex)
    for host, _ in SECONDARY:
        pl = {"host": host, "key": KEY_SITE, "keyLocation": f"https://{host}/{KEY_SITE}.txt",
              "urlList": [f"https://{host}/{f}" for f in FILES]}
        try:
            req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(pl).encode(),
                                         headers={"Content-Type": "application/json; charset=utf-8"})
            print(f"  {host}", urllib.request.urlopen(req, timeout=25).status, len(pl["urlList"]), "urls")
        except Exception as ex:
            print(f"  {host} ERR", ex)

    print("== 5. 线上校验（canonical 是否都指向主站）==")
    UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
    bad = []
    for host in (MAIN, "shop.youxindev.cn", "youxindev.site"):
        for f in FILES:
            u = f"https://{host}/{f}?v={STAMP}"
            try:
                r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20)
                b = r.read().decode("utf8", "replace")
                canon = [x for x in b.split('rel="canonical"') if True]
                import re
                m = re.search(r'rel="canonical" href="([^"]+)"', b)
                cv = m.group(1) if m else "NONE"
                ok = cv.startswith(f"https://{MAIN}/")
                print(f"  {host:22} {f:26} {r.status} canon={cv} {'OK' if ok else 'BAD'}")
                if not ok:
                    bad.append((host, f, cv))
            except Exception as ex:
                print(f"  {host}/{f} ERR {str(ex)[:60]}")
                bad.append((host, f, "ERR"))
    print("\nFAILS:", fails, "BAD_CANON:", bad)
    dom.close(); hk.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())

# -*- utf-8 -*-
"""百度主动推送（配额感知，轮转提交）
用法：python baidu_push.py [数量，默认 20]
队列：out/geo_bench/_baidu_queue.txt，每行一个 URL；已成功提交的记到 _baidu_done.txt
"""
import os, sys, json, time, urllib.request, urllib.error, random

Q = r"F:\cc\products\_dsh_home\out\geo_bench\_baidu_queue.txt"
DONE = r"F:\cc\products\_dsh_home\out\geo_bench\_baidu_done.txt"
LOG = r"F:\cc\products\_dsh_home\out\geo_bench\_baidu_push.log"
TOKEN = "yauJHLfY5pMundI9"
SITE = "https://www.youxindev.cn"
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 20


def load(p):
    return [l.strip() for l in open(p, encoding="utf-8") if l.strip()] if os.path.exists(p) else []


def build_queue():
    urls = [f"{SITE}/delivery.html", f"{SITE}/qa.html", f"{SITE}/fuyang.html",
            f"{SITE}/linping.html", f"{SITE}/tonglu.html", f"{SITE}/jiande.html"]
    for f in ["qa-local-price.html", "qa-industry-params.html", "qa-small-trade.html"]:
        urls.append(f"{SITE}/{f}")
    import re
    sm = urllib.request.urlopen(SITE + "/sitemap.xml", timeout=20).read().decode("utf-8", "ignore")
    for u in re.findall(r"<loc>(.*?)</loc>", sm):
        if u not in urls:
            urls.append(u)
    sm = urllib.request.urlopen(SITE + "/sitemap-local.xml", timeout=20).read().decode("utf-8", "ignore")
    locs = re.findall(r"<loc>(.*?)</loc>", sm)
    return urls + locs


def main():
    done = set(load(DONE))
    if not os.path.exists(Q):
        open(Q, "w", encoding="utf-8").write("\n".join(build_queue()))
    urls = [u for u in load(Q) if u not in done][:LIMIT]
    if not urls:
        print("队列已空，重建并从头轮转")
        open(Q, "w", encoding="utf-8").write("\n".join(build_queue()))
        urls = load(Q)[:LIMIT]
    body = "\n".join(urls).encode()
    req = urllib.request.Request(f"http://data.zz.baidu.com/urls?site={SITE}&token={TOKEN}",
                                data=body, headers={"Content-Type": "text/plain"})
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
    except urllib.error.HTTPError as e:
        r = json.loads(e.read().decode() or "{}")
        r.setdefault("error", e.code)
    print(json.dumps(r, ensure_ascii=False))
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S") + " " + json.dumps(r, ensure_ascii=False) + "\n")
    if r.get("success"):
        with open(DONE, "a", encoding="utf-8") as f:
            f.write("\n".join(urls) + "\n")
        print(f"已提交 {r['success']} 条，剩余配额 {r.get('remain')}")


main()

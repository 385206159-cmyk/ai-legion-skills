"""批量抓取小工具：给 URL/CSS 选择器，出 JSONL。默认只抓公开页面，遵守 robots.txt。

用法：
  python scripts/scrape.py --url https://example.com --css "h1::text" --out out.jsonl
  python scripts/scrape.py --urls urls.txt --css "a::text" --delay 2
"""
import argparse, json, os, sys, time, urllib.robotparser
from urllib.parse import urlparse

CA = r"C:\ProgramData\certs\cacert.pem"
if os.path.exists(CA):
    os.environ.setdefault("CURL_CA_BUNDLE", CA)

def robots_ok(url, ua="legion-bot"):
    try:
        p = urlparse(url)
        rp = urllib.robotparser.RobotFileParser()
        rp.set_url(f"{p.scheme}://{p.netloc}/robots.txt")
        rp.read()
        return rp.can_fetch(ua, url)
    except Exception:
        return True

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", action="append", default=[])
    ap.add_argument("--urls", help="文本文件，一行一个 URL")
    ap.add_argument("--css", required=True, help='如 ".quote .text::text"')
    ap.add_argument("--out", default="out.jsonl")
    ap.add_argument("--delay", type=float, default=1.0)
    ap.add_argument("--respect-robots", default="1", choices=["0", "1"])
    a = ap.parse_args()

    from scrapling.fetchers import Fetcher
    targets = list(a.url)
    if a.urls:
        targets += [l.strip() for l in open(a.urls, encoding="utf-8") if l.strip()]

    with open(a.out, "w", encoding="utf-8") as f:
        for i, u in enumerate(targets):
            if i and a.delay:
                time.sleep(a.delay)
            if a.respect_robots == "1" and not robots_ok(u):
                f.write(json.dumps({"url": u, "skipped": "robots_disallow"}, ensure_ascii=False) + "\n")
                print("SKIP robots", u)
                continue
            try:
                page = Fetcher.get(u, timeout=30)
                vals = page.css(a.css).getall()
                f.write(json.dumps({"url": u, "status": page.status, "count": len(vals), "items": vals}, ensure_ascii=False) + "\n")
                print("OK", page.status, len(vals), u)
            except Exception as e:
                f.write(json.dumps({"url": u, "error": f"{type(e).__name__}: {e}"}, ensure_ascii=False) + "\n")
                print("ERR", u, type(e).__name__)
    print("->", a.out)

if __name__ == "__main__":
    main()

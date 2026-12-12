# -*- utf-8 -*-
"""服务器端：248 本地页补 dateModified 新鲜度信号（幂等）"""
import glob, sys
DRY = "--all" not in sys.argv
DATE = "2026-12-12"
MARK = "article:modified_time"
n = 0
files = sorted(glob.glob("/srv/leadgen/local/*/*/*/index.html"))
for p in files:
    s = open(p, encoding="utf-8").read()
    if MARK in s:
        continue
    url = "https://www.youxindev.cn" + p.replace("/srv/leadgen", "").replace("/index.html", "/")
    block = ('<meta property="article:modified_time" content="%sT00:00:00+08:00">'
             '<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebPage",'
             '"@id":"%s","dateModified":"%s","datePublished":"%s"}</script>') % (DATE, url, DATE, DATE)
    s = s.replace("</head>", block + "</head>", 1)
    n += 1
    if not DRY:
        open(p, "w", encoding="utf-8").write(s)
print("补新鲜度:", n, "/", len(files), "DRY" if DRY else "APPLY")

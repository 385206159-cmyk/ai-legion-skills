# -*- coding: utf-8 -*-
"""主站 7 页线上体检：FAQPage / 品牌 / 价格 / 禁用词 / 反引号残留 / canonical"""
import urllib.request, re
FILES = ["qa.html", "qa-local-price.html", "qa-industry-params.html",
         "qa-cert-capacity.html", "qa-small-trade.html", "qa-ai-budget.html", "qa-ai-scene.html"]
BAN = ["赋能", "闭环", "一站式", "打造", "助力", "深耕", "专业团队", "行业领先", "解决方案提供商", "生态"]
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
print(f"{'page':26}{'code':>5}{'FAQ':>6}{'品牌':>6}{'价格':>5}{'禁词':>5}{'反引号':>6}")
for f in FILES:
    u = f"https://www.youxindev.cn/{f}"
    r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20)
    b = r.read().decode("utf8", "replace")
    tick = b.count(chr(96))
    print(f"{f:26}{r.status:>5}{str('FAQPage' in b):>6}{str('佑心' in b):>6}"
          f"{len(re.findall(r'(6800|1.28|3000)', b)):>5}"
          f"{sum(b.count(x) for x in BAN):>5}{tick:>6}")
# 首页入口
h = urllib.request.urlopen(urllib.request.Request("https://www.youxindev.cn/", headers=UA), timeout=20).read().decode("utf8", "replace")
print("\n首页 /qa.html 入口:", '<a href="/qa.html">常见问题</a>' in h, "字节:", len(h))

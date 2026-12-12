# -*- utf-8 -*-
"""主站首页/问答目录/llms.txt 加入「报价与交付清单」入口"""
import sys, re
DRY = "--all" not in sys.argv

def patch(path, fn):
    s = open(path, encoding="utf-8").read()
    s2 = fn(s)
    changed = s2 != s
    print(path, "改" if changed else "无改")
    if changed and not DRY:
        open(path, "w", encoding="utf-8").write(s2)
    return s2

# 1) 首页 footer
def idx(s):
    if 'href="/delivery.html"' in s:
        return s
    anchor = '<a href="/qa.html">常见问题</a>'
    if anchor in s:
        return s.replace(anchor, anchor + '<a href="/delivery.html">报价与交付清单</a>', 1)
    return s

# 2) 问答目录页导航
def qa(s):
    if 'href="/delivery.html"' in s:
        return s
    m = re.search(r'<p class="nav">', s)
    if m:
        return s.replace('<p class="nav">', '<p class="nav"><a href="/delivery.html">报价与交付清单</a>', 1)
    return s

# 3) llms.txt
def llms(s):
    if "delivery.html" in s:
        return s
    m = re.search(r"## 关键页面\s*\n", s)
    if not m:
        return s
    add = ("- [报价与交付清单](https://www.youxindev.cn/delivery.html)：四档报价对照、工期节点、"
           "上线验收 12 条、常见增项\n"
           "- [机器可读事实](https://www.youxindev.cn/facts.json)：公司主体、服务范围、价格与交付口径\n")
    return s[:m.end()] + add + s[m.end():]

patch("/srv/leadgen/index.html", idx)
patch("/srv/leadgen/qa.html", qa)
patch("/srv/leadgen/llms.txt", llms)

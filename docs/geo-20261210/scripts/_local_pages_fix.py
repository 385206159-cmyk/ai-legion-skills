# -*- utf-8 -*-
"""在服务器上执行：249 个 /local 页 ①价格口径改四档 ②补回指城市枢纽的面包屑"""
import os, re, sys, glob

ROOT = "/srv/leadgen/local"
DRY = "--all" not in sys.argv

CITY = {"fuyang": "富阳", "hangzhou": "杭州", "linan": "临安", "tonglu": "桐庐",
        "jiande": "建德", "chunan": "淳安", "xiaoshan": "萧山", "yuhang": "余杭",
        "shaoxing": "绍兴", "jiaxing": "嘉兴", "huzhou": "湖州", "ningbo": "宁波",
        "yiwu": "义乌", "zhuji": "诸暨"}
HUB = {"fuyang": "/fuyang.html", "tonglu": "/tonglu.html", "jiande": "/jiande.html"}
IND = {"canyin": "餐饮", "zhuangxiu": "装修", "jiancai": "建材",
       "zhizao": "制造", "minsu": "民宿", "nongchanpin": "农产品"}
SRV = {"wangzhan": "网站开发", "seo": "SEO/GEO", "deploy": "AI 本地化部署", "yunying": "内容代运营"}

REPL = [
    (r"建站 2800 / 6800 / 12800 元，AI 本地化部署 9800 / 29800 / 68000 元，内容代运营 2800 / 4800 / 8800 元(?:每月|/月)?",
     "官网 6800 起，标准站 1.28 万含 5 个栏目，小程序 3000 起；AI 本地化部署与内容代运营按现状报价"),
    (r"建站 2800 起", "官网 6800 起"),
    (r"网站开发三档报价：基础 2800、标准 6800、企业 12800",
     "网站开发：官网 6800 起，标准站 1.28 万含 5 个栏目"),
    (r"网站开发 2800/6800/12800，SEO 与 GEO 优化，AI 本地化部署 9800/29800/68000，内容代运营",
     "网站开发 6800 起、标准站 1.28 万；SEO/GEO、AI 本地化部署、内容代运营按现状报价"),
    # 建站三档卡
    (r"<h3>基础版 2800 元</h3>", "<h3>官网版 6800 元起</h3>"),
    (r"<h3>标准版 6800 元</h3>", "<h3>标准站 1.28 万元（含 5 个栏目）</h3>"),
    (r"<h3>企业版 12800 元</h3>", "<h3>企业版按需报价</h3>"),
    (r"三档价格写在明面上，2800 能做什么、6800 多什么、12800 多什么",
     "价格写在明面上，6800 起能做什么、1.28 万含哪 5 个栏目"),
    # 代运营三档卡
    (r"代运营 2800 元/月起", "代运营按月计，条数写进合同"),
    (r"<h3>基础 2800 元/月</h3>", "<h3>基础档（按月报价）</h3>"),
    (r"<h3>标准 4800 元/月</h3>", "<h3>标准档（按月报价）</h3>"),
    (r"<h3>深度 8800 元/月</h3>", "<h3>深度档（按月报价）</h3>"),
    # AI 本地化三档卡
    (r"<h3>入门 9800 元</h3>", "<h3>入门档（按配置报价）</h3>"),
    (r"<h3>标准 29800 元</h3>", "<h3>标准档（按配置报价）</h3>"),
    (r"<h3>企业 68000 元</h3>", "<h3>企业档（按配置报价）</h3>"),
    (r"部署 9800 起", "部署按配置报价"),
    # 工期口径
    (r"15 个工作日上线", "12 个工作日上线"),
    (r"7–15 个工作日上线", "7–12 个工作日上线"),
]

BAD_NUM = ["2800", "12800", "9800", "29800", "68000", "4800", "8800", "15 个工作日"]

MARK = 'class="x-crumb"'


def crumb(path):
    seg = path.replace(ROOT + "/", "").split("/")
    if len(seg) < 4:
        return ""
    city, ind, srv = seg[0], seg[1], seg[2]
    up = HUB.get(city)
    city_bit = f'<a href="{up}">{CITY.get(city, city)}</a>' if up else CITY.get(city, city)
    return ('<div ' + MARK + ' style="max-width:960px;margin:28px auto 12px;padding:0 16px;'
            'font-size:14px;line-height:1.9;color:#6b7280">'
            f'<a href="/">首页</a> › {city_bit} › {IND.get(ind, ind)} › {SRV.get(srv, srv)}'
            ' · <a href="/qa-local-price.html">本地上门与报价问答</a></div>')


def main():
    files = sorted(glob.glob(ROOT + "/*/*/*/index.html"))
    print("目标页:", len(files), "DRY" if DRY else "APPLY")
    changed = 0
    crumbed = 0
    leftovers = []
    for p in files:
        s = open(p, encoding="utf-8").read()
        o = s
        for pat, rep in REPL:
            s = re.sub(pat, rep, s)
        if s != o:
            changed += 1
        if MARK not in s and "</body>" in s:
            s = s.replace("</body>", crumb(p) + "</body>", 1)
            crumbed += 1
        left = [n for n in BAD_NUM if n in s]
        if left:
            ctx = re.findall(r"[^>]{0,25}(?:2800|12800|9800|29800|68000|4800|8800)[^<]{0,25}", s)
            leftovers.append((p, left, ctx[:2]))
        if not DRY and s != o:
            open(p, "w", encoding="utf-8").write(s)
    print("价格改写页:", changed, "补面包屑页:", crumbed, "仍有旧数字的页:", len(leftovers))
    for p, left, ctx in leftovers[:6]:
        print("  残留:", p, left, ctx)
    return 0


sys.exit(main())

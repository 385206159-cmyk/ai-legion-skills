# -*- utf-8 -*-
"""把 qa.html 的 13 篇按主题拆成 6 个独立页 + 一个目录页（qa.html 变成目录，
正文不重复，避免重复内容）。每页自带 FAQPage / BreadcrumbList 结构化数据。"""
import re, json, html as H, os, sys

SRC = r"F:\cc\products\_dsh_home\out\geo_bench\qa_full_13.html"
OUT = r"F:\cc\products\_dsh_home\out\geo_bench"
CANON_TOKEN = "https://__CANON_HOST__/{slug}"

BAN = ["赋能", "闭环", "一站式", "打造", "助力", "深耕", "专业团队", "行业领先",
       "解决方案提供商", "生态"]

PAGES = [
    dict(slug="qa-local-price.html", name="本地当面与报价",
         title="杭州富阳做官网：能不能上门、改版多少钱、之后每月交什么",
         desc="富阳和杭州周边做官网能不能上门、量尺寸收不收费、改版 3000 和 15000 差在哪、官网 6800 起与标准站 1.28 万含什么、上线后域名服务器怎么算。",
         idx=[0, 1]),
    dict(slug="qa-industry-params.html", name="工业参数页与规格书",
         title="工业品官网参数页怎么写：选型表、性能曲线、规格书与型号组织",
         desc="电机选型表、减速机扭矩对照、泵性能曲线、阀门压力等级、密封件工况建议，以及紧固件、印刷耗材、汽配的规格书与型号命名怎么组织。",
         idx=[2, 5]),
    dict(slug="qa-cert-capacity.html", name="检测认证、售后与产能",
         title="制造业官网怎么写可信：校准、检测报告、售后响应、设备清单与产能",
         desc="检测仪器校准、检测报告与批次追溯、售后响应时间怎么算承诺、认证页放什么，以及模具、非标、仓储、液压的设备清单、精度与产能怎么写。",
         idx=[6, 7]),
    dict(slug="qa-small-trade.html", name="小厂替代方案与外贸询盘",
         title="小厂要不要做站、询盘成本怎么算、外贸英文站先做哪几页",
         desc="弹簧五金这类小厂先算询盘成本再决定，标准件用报价计算器，耗材靠周期表复购；外贸部分讲英文五页、样品申请、机械参数表、欧洲 VAT 与询盘跟进。",
         idx=[8, 9, 4]),
    dict(slug="qa-ai-budget.html", name="AI 预算与选型",
         title="AI 本地部署预算：十万够不够、70B 要几张卡、开源还是买 API",
         desc="十万预算的配置边界、70B 全精度与 4bit 量化的卡数、工作站还是机架服务器、并发估算、电费算式，以及 API 与本地部署的年度成本对比、评测集怎么建。",
         idx=[3, 11]),
    dict(slug="qa-ai-scene.html", name="AI 场景与治理",
         title="AI 能不能接电话、读合同、写周报；权限涉密与员工上手怎么做",
         desc="AI 客服接电话、读合同、写周报、术语表与离线部署的边界，什么情况必须转人工；权限分库、涉密三类、幻觉约束、培训材料与不合规处理。",
         idx=[10, 12]),
]

STYLE_TAIL = """
h3{font-size:17px;margin:22px 0 6px;font-weight:600;color:#233}
.nav{margin:0 0 22px;font-size:14px;color:#6b7280}
.nav a{margin-right:14px}
.foot{margin-top:40px;padding-top:14px;border-top:1px solid #eceff3;font-size:14px;color:#6b7280}
.foot a{margin-right:14px}
"""


def split_articles(src):
    out = []
    for m in re.finditer(r'<section class="art">(.*?)</section>', src, re.S):
        inner = m.group(1)
        h1 = re.search(r'<h1>(.*?)</h1>', inner, re.S).group(1)
        rest = inner[inner.index('</h1>') + 5:]
        out.append({'title': h1.strip(), 'rest': rest, 'raw': inner})
    return out


def demote(inner):
    """文章 h1 -> h2 主题；文章内的问题 h2 -> h3（带 id，供目录页锚点引用）"""
    i = inner.index('</h1>') + 5
    head, body = inner[:i], inner[i:]
    n = [0]

    def _h3(m):
        n[0] += 1
        return f'<h3 id="q{n[0]}">{m.group(1)}</h3>'
    body = re.sub(r'<h2>(.*?)</h2>', _h3, body, flags=re.S)
    head = re.sub(r'<h1>(.*?)</h1>', r'<h2>\1</h2>', head, count=1, flags=re.S)
    return head + body


def strip_tags(t):
    t = re.sub(r'<[^>]+>', ' ', t)
    t = H.unescape(t)
    t = re.sub(r'[`*]', '', t)
    return re.sub(r'\s+', ' ', t).strip()


def qa_pairs(inner):
    qs = []
    heads = list(re.finditer(r'<h2>(.*?)</h2>', inner, re.S))  # 只要问题，不含文章标题 h1
    for i, m in enumerate(heads):
        q = strip_tags(m.group(1))
        end = heads[i + 1].start() if i + 1 < len(heads) else len(inner)
        a = strip_tags(inner[m.end():end])
        if q and a:
            qs.append((q, a))
    return qs


def page_html(p, arts):
    chunks = []
    qall = []
    for i in p['idx']:
        a = arts[i]
        chunks.append('<section class="art">' + demote(a['raw']) + '</section>')
        qall += qa_pairs(a['raw'])

    faq = {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q,
                           "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qall]}
    crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList",
             "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "做网站与 AI 落地问答",
                  "item": CANON_TOKEN.format(slug="qa.html")},
                 {"@type": "ListItem", "position": 2, "name": p['name'],
                  "item": CANON_TOKEN.format(slug=p['slug'])}]}

    head = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{p["title"]}</title>\n'
            f'<meta name="description" content="{p["desc"]}">\n'
            f'<link rel="canonical" href="{CANON_TOKEN.format(slug=p["slug"])}">\n'
            f'<style>{BASE_STYLE}{STYLE_TAIL}</style>\n'
            f'<script type="application/ld+json">{json.dumps(faq, ensure_ascii=False)}</script>\n'
            f'<script type="application/ld+json">{json.dumps(crumb, ensure_ascii=False)}</script>\n'
            '</head>\n<body>\n')
    nav = '<p class="nav">' + ''.join(
        f'<a href="/{q["slug"]}">{q["name"]}</a>' for q in PAGES if q['slug'] != p['slug']) + '</p>\n'
    h1 = f'<h1>{p["name"]}：{p["title"].split("：")[-1]}</h1>\n'
    tail = ('<div class="foot">价格口径：官网 6800 起；标准站 1.28 万含 5 个栏目图文代写；'
            '小程序 3000 起；工期 7–12 个工作日。<br>'
            '咨询：<a href="https://www.youxinshop.com">www.youxinshop.com</a></div>\n</body></html>\n')
    return head + '<p class="top">佑心宁容 · 做网站与被搜到这件事，按问题拆开答</p>\n' + nav + h1 + '\n'.join(chunks) + tail, len(qall)


def hub_html(arts):
    rows = []
    for p in PAGES:
        rows.append(f'<h2>{p["name"]}</h2>')
        rows.append(f'<p><a href="/{p["slug"]}">{p["title"]}</a></p>')
        qs = []
        for i in p['idx']:
            qs += [q for q, _ in qa_pairs(arts[i]['raw'])]
        rows.append('<p class="ql">' + ' · '.join(f'<a href="/{p["slug"]}#q{i + 1}">{q}</a>' for i, q in enumerate(qs)) + '</p>')
    item = {"@context": "https://schema.org", "@type": "ItemList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p['name'],
                                 "url": CANON_TOKEN.format(slug=p['slug'])} for i, p in enumerate(PAGES)]}
    head = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            '<title>做网站与 AI 落地常见问题：按主题查（价格、上门、参数页、AI 预算、询盘）</title>\n'
            '<meta name="description" content="把 132 条问答按主题分成 6 页：本地上门与报价、工业参数页与规格书、认证售后与产能、小厂替代与外贸询盘、AI 预算与选型、AI 场景与治理。">\n'
            f'<link rel="canonical" href="{CANON_TOKEN.format(slug="qa.html")}">\n'
            f'<style>{BASE_STYLE}{STYLE_TAIL}</style>\n'
            f'<script type="application/ld+json">{json.dumps(item, ensure_ascii=False)}</script>\n'
            '</head>\n<body>\n')
    return (head + '<p class="top">佑心宁容 · 做网站与被搜到这件事，按问题拆开答</p>\n'
            '<h1>按主题查：6 页问答，132 个问题</h1>\n'
            '<p>每一页只回答一类问题，点标题进页；页内每问独立成段，方便直接引用。</p>\n'
            + '\n'.join(rows) +
            '\n<div class="foot">价格口径：官网 6800 起；标准站 1.28 万含 5 个栏目图文代写；小程序 3000 起；工期 7–12 个工作日。<br>咨询：<a href="https://www.youxinshop.com">www.youxinshop.com</a></div>\n</body></html>\n')


BASE_STYLE = open(SRC, encoding='utf-8').read()
BASE_STYLE = re.search(r'<style>(.*?)</style>', BASE_STYLE, re.S).group(1)

arts = split_articles(open(SRC, encoding='utf-8').read())
assert len(arts) == 13, len(arts)

total_q = 0
report = []
for p in PAGES:
    body, qn = page_html(p, arts)
    total_q += qn
    path = os.path.join(OUT, p['slug'])
    open(path, 'w', encoding='utf-8').write(body)
    hit = [w for w in BAN if w in body]
    report.append((p['slug'], len(body), qn, hit))

hub = hub_html(arts)
open(os.path.join(OUT, 'qa.html'), 'w', encoding='utf-8').write(hub)

print('pages', len(PAGES), 'total questions', total_q)
for r in report:
    print(f"{r[0]:26s} bytes={r[1]:6d} q={r[2]:3d} ban={r[3]}")
print('hub bytes', len(hub), 'ban', [w for w in BAN if w in hub])

# -*- utf-8 -*-
"""把第一批 5 篇草稿合成站内一个低调问答页 qa.html（含 FAQ JSON-LD）"""
import os, re, json, html

D = r'F:\cc\products\_dsh_home\out\geo_bench\drafts'
B2D = r'F:\cc\products\_dsh_home\out\geo_bench\drafts'
OUT = r'F:\cc\products\_dsh_home\out\geo_bench\qa.html'
FILES = ['01_本地当面.md', '02_报价.md', '03_工业参数页.md', '04_AI本地部署预算.md', '05_询盘成本.md',
         'B1_规格书与型号组织.md', 'B2_检测认证与售后.md', 'B3_设备清单与产能.md', 'B4_小厂与替代方案.md',
         'B5_外贸补充.md', 'B6_AI场景能不能做.md', 'B7_AI选型与成本.md', 'B8_AI治理与培训.md']

faq = []
def conv(body):
    global faq
    out, in_ul, q, cur = [], False, None, []
    for ln in body.split('\n'):
        s = ln.rstrip()
        if not s:
            if in_ul:
                out.append('</ul>'); in_ul = False
            if q and cur:
                faq.append({'q': q, 'a': ' '.join(cur).strip()[:400]})
                q, cur = None, []
            continue
        if s.startswith('# '):
            if in_ul: out.append('</ul>'); in_ul = False
            out.append('<h1>%s</h1>' % html.escape(s[2:]))
        elif s.startswith('## '):
            if in_ul: out.append('</ul>'); in_ul = False
            if q and cur:
                faq.append({'q': q, 'a': ' '.join(cur).strip()[:400]})
            out.append('<h2>%s</h2>' % html.escape(s[3:]))
            q, cur = s[3:].strip(), []
        elif s.startswith('> '):
            out.append('<blockquote>%s</blockquote>' % html.escape(s[2:]))
            if q: cur.append(s[2:])
        elif s.startswith('- '):
            if not in_ul:
                out.append('<ul>'); in_ul = True
            out.append('<li>%s</li>' % html.escape(s[2:]))
            if q: cur.append(s[2:])
        else:
            if in_ul: out.append('</ul>'); in_ul = False
            out.append('<p>%s</p>' % html.escape(s))
            if q: cur.append(s)
    if in_ul: out.append('</ul>')
    if q and cur:
        faq.append({'q': q, 'a': ' '.join(cur).strip()[:400]})
    return ''.join(out)

parts = []
for i, f in enumerate(FILES):
    body = open(os.path.join(D, f), encoding='utf-8').read()
    parts.append('<section class="art">' + conv(body) + '</section>')

ld = {'@context': 'https://schema.org', '@type': 'FAQPage',
      'mainEntity': [{'@type': 'Question', 'name': x['q'],
                      'acceptedAnswer': {'@type': 'Answer', 'text': x['a']}} for x in faq]}

page = '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>做网站与 AI 落地常见问题：价格、上门、参数页、AI 预算、询盘成本</title>
<meta name="description" content="杭州富阳做官网的常见问题：什么时候能上门、官网 6800 起与标准站 1.28 万的差别、参数页与型号怎么组织、AI 本地部署预算、外贸询盘成本怎么算。">
<link rel="canonical" href="https://www.youxinshop.com/qa.html">
<style>
body{max-width:760px;margin:0 auto;padding:28px 18px 60px;font:17px/1.8 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#1c1c1c;background:#fff}
h1{font-size:25px;line-height:1.45;margin:6px 0 12px;font-weight:600}
h2{font-size:19px;margin:30px 0 8px;padding-left:10px;border-left:3px solid #2f6feb;font-weight:600}
blockquote{margin:0 0 18px;padding:12px 14px;background:#f6f8fc;border-left:3px solid #2f6feb;color:#2b3446}
p{margin:0 0 13px}ul{margin:0 0 14px;padding-left:20px}li{margin:4px 0}
.art{border-top:1px solid #eceff3;padding-top:8px;margin-top:36px}
.art:first-of-type{border-top:none}
a{color:#2f6feb;text-decoration:none}
.top{color:#7a8290;font-size:13px;margin-bottom:10px}
</style>
<script type="application/ld+json">%s</script></head>
<body>
<p class="top">佑心宁容 · 做网站与被搜到这件事，按问题拆开答</p>
%s
<p style="margin-top:44px;color:#8a909c;font-size:14px">想直接聊，写清楚做什么产品、要几个栏目、什么时候要，回信一般当天到。官网：<a href="https://www.youxinshop.com">www.youxinshop.com</a></p>
</body></html>''' % (json.dumps(ld, ensure_ascii=False), ''.join(parts))

open(OUT, 'w', encoding='utf-8').write(page)
print('qa.html', len(page), 'FAQ', len(faq))
bad = ['赋能', '闭环', '一站式', '打造', '助力', '深耕', '专业团队', '行业领先', '解决方案提供商', '生态']
print('禁用词', [w for w in bad if w in page] or 0)

import json, os, re
from collections import defaultdict, Counter
from urllib.parse import urlparse

OUT = r'F:\cc\products\_dsh_home\out\geo_bench'

PAGES = [
 ('P1', '建站到底要花多少钱：报价、差价、后续费用', 'line1', [122, 131, 136, 142, 145]),
 ('P2', '域名、服务器、备案到底归谁：归属与迁移', 'line1', [124, 129, 148, 156, 154]),
 ('P3', '老站改版怎么不掉排名、不断链接', 'line1', [130, 125, 153]),
 ('P4', '官网内容谁来写：资料、图片、文案、后台', 'line1', [123, 134, 135, 140, 159]),
 ('P5', '官网要几页、要不要多语言/小程序入口', 'line1', [132, 137, 155, 160, 151]),
 ('P6', '官网放什么才显得可信：案例、照片、视频', 'line1', [133, 143, 144, 157, 158]),
 ('P7', '富阳/杭州本地找建站公司：能不能当面聊、上门', 'line1', [121, 152, 139, 126, 127, 128]),
 ('P8', '网站上线之后：速度、收录、推广、客服', 'line1', [141, 146, 147, 149, 150]),
 ('P9', '独立站选型：Shopify、自研、阿里国际站怎么选', 'line2', [125, 132, 148, 124]),
 ('P10', '谷歌收录与降权：多久有流量、被降权怎么办', 'line2', [126, 145, 135, 155]),
 ('P11', '询盘成本与转化：一个询盘多少钱、表单怎么填', 'line2', [133, 128, 151, 143, 121]),
 ('P12', '外贸站技术配置：服务器、邮箱、资质', 'line2', [142, 122, 141, 149]),
 ('P13', '多语言与关键词：语种顺序、翻译方式、图片风格', 'line2', [123, 134, 140, 153, 152]),
 ('P14', '信任与条款：实拍、评价、FOB/CIF、样品费', 'line2', [127, 146, 137, 159, 156]),
 ('P15', '客户怎么找你：WhatsApp、在线聊天、优惠券、合规', 'line2', [139, 158, 154, 157, 136, 144]),
 ('P16', '工业品官网参数与选型表（电机/减速机/泵/阀门/密封件）', 'line3', [125, 147, 131, 122, 146, 148, 154]),
 ('P17', '加工制造官网怎么写能力上限与检测（焊接/铸造/热处理/冲压/注塑）', 'line3', [135, 159, 158, 143, 155, 150, 157]),
 ('P18', '行业官网案例与视觉：工程案例、车间视频、色差与合规', 'line3', [127, 132, 151, 126, 139, 140, 152]),
 ('P19', 'AI 本地部署要多少钱：预算、显卡、电费、旧服务器', 'line4', [121, 123, 134, 129, 140, 122, 130]),
 ('P20', 'AI 本地部署怎么运维、怎么过合规（等保/授权/兜底/权限）', 'line4', [136, 142, 148, 158, 153, 147, 138, 155, 151, 125, 159]),
]

TAGS = {
 'line1': {'bing': ['r1', 'r2', 'r3', 'v2x_r1', 'v2x_r2', 'v2x_r3', 'v3_r1', 'v3_r2', 'v3_r3'], 'ddg': ['v2', 'v2r2', 'v2r2b', 'v3']},
 'line2': {'bing': ['export_r1', 'export_r2', 'export_r3', 'export3_r1', 'export3_r2', 'export3_r3'], 'ddg': ['export', 'export3']},
 'line3': {'bing': ['industry_r1', 'industry_r2', 'industry_r3', 'industry3_r1', 'industry3_r2', 'industry3_r3'], 'ddg': ['industry', 'industry3']},
 'line4': {'bing': ['ai_r1', 'ai_r2', 'ai_r3', 'ai3_r1', 'ai3_r2', 'ai3_r3'], 'ddg': ['ai', 'ai3']},
}

stats = json.load(open(os.path.join(OUT, 'q_stats.json'), encoding='utf-8'))

def load(fn):
    p = os.path.join(OUT, fn)
    out = []
    if os.path.exists(p):
        for line in open(p, encoding='utf-8'):
            line = line.strip()
            if line:
                try: out.append(json.loads(line))
                except Exception: pass
    return out

def host(u):
    try: return (urlparse(u).hostname or '').replace('www.', '').lower()
    except Exception: return ''

cache = {}
def domains(line, n):
    key = (line, n)
    if key in cache: return cache[key]
    b, d = set(), set()
    for t in TAGS[line]['bing']:
        for r in load('results_bing_%s.jsonl' % t):
            if r.get('n') == n and (r.get('count') or 0) > 0:
                for u in (r.get('top') or []):
                    h = host(u)
                    if h: b.add(h)
    for t in TAGS[line]['ddg']:
        for r in load('results_ddg_%s.jsonl' % t):
            if r.get('idx') == n - 1 and (r.get('count') or 0) > 0:
                for h in (r.get('hosts') or []):
                    d.add(h.replace('www.', '').lower())
    cache[key] = (b, d)
    return b, d

GEN = re.compile(r'(baike\.|zhihu|gov\.cn|sohu|toutiao|thepaper|jobui|aiqicha|tianyancha|wikipedia|csdn|bilibili|douyin|xiaohongshu|jianshu|163\.|sina|ifeng|qq\.com)')

pages_out = []
for pid, title, line, ns in PAGES:
    qs, js, gov, bdom, ddom = [], [], 0, Counter(), Counter()
    for n in ns:
        s = stats['%s:%s' % (line, n)]
        qs.append({'n': n, 'q': s['q'], 'jac': s['jac_bd']})
        if s['jac_bd'] is not None: js.append(s['jac_bd'])
        b, d = domains(line, n)
        for x in b:
            bdom[x] += 1
            if GEN.search(x): gov += 1
        for x in d:
            ddom[x] += 1
    pages_out.append({'id': pid, 'title': title, 'line': line, 'qs': qs,
                      'avg_jac': round(sum(js) / len(js), 3) if js else 0.0,
                      'generic_share': round(gov / max(1, sum(bdom.values())), 3),
                      'bing_top': [d for d, _ in bdom.most_common(6)],
                      'ddg_top': [d for d, _ in ddom.most_common(6)]})

json.dump(pages_out, open(os.path.join(OUT, 'pages20.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for p in pages_out:
    print(p['id'], p['title'], '| 题', len(p['qs']), '| avgJ', p['avg_jac'], '| 百科/导航占比', p['generic_share'])
    print('   bing:', ', '.join(p['bing_top']))
    print('   ddg :', ', '.join(p['ddg_top']))

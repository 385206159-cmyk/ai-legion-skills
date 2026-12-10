# -*- utf-8 -*-
"""把 360 结果并入 20 页清单：为每页算 360 头部域名，写回 pages20.json"""
import json, os, collections

OUT = r'F:\cc\products\_dsh_home\out\geo_bench'
TAGS = {'line1': ['v3'], 'line2': ['export3'], 'line3': ['industry3'], 'line4': ['ai3']}

def load_so(line):
    best = {}
    for tag in TAGS[line]:
        p = os.path.join(OUT, 'results_so_%s.jsonl' % tag)
        if not os.path.exists(p):
            continue
        for raw in open(p, encoding='utf-8'):
            raw = raw.strip()
            if not raw:
                continue
            r = json.loads(raw)
            if r.get('error'):
                continue
            n = r['n']
            if n not in best or (r.get('count') or 0) > (best[n].get('count') or 0):
                best[n] = r
    return best

so = {k: load_so(k) for k in TAGS}

pages = json.load(open(os.path.join(OUT, 'pages20.json'), encoding='utf-8'))
generic_hosts = ('baike.baidu.com', 'zhidao.baidu.com', 'wenda.so.com', 'zhihu.com', 'sohu.com')

for p in pages:
    line = p['line']
    cnt = collections.Counter()
    empty = 0
    for q in p['qs']:
        r = so[line].get(q['n'])
        if not r or (r.get('count') or 0) == 0:
            empty += 1
            continue
        for d in r['top']:
            cnt[d] += 1
    p['so_top'] = [d for d, _ in cnt.most_common(6)]
    p['so_empty'] = empty
    p['so_coverage'] = len(p['qs']) - empty
    p['so_generic_share'] = round(sum(c for d, c in cnt.items() if d in generic_hosts) / max(1, sum(cnt.values())), 3)

json.dump(pages, open(os.path.join(OUT, 'pages20.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('页数', len(pages), '| 360 平均覆盖', round(sum(p['so_coverage'] / len(p['qs']) for p in pages) / len(pages), 3))
for p in pages[:5]:
    print(p['id'], p['so_coverage'], '/', len(p['qs']), '空', p['so_empty'], '首位', (p['so_top'][:2] or ['—']))

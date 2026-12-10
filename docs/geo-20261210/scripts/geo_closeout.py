# -*- utf-8 -*-
"""GEO 收口分析：①Bing 轮次间位次波动 ②360 缺口 ③未入 20 页的备选题"""
import json, os, re
from collections import defaultdict, Counter
from urllib.parse import urlparse

OUT = r'F:\cc\products\_dsh_home\out\geo_bench'
TAGS = {
 'line1': ['r2', 'r2', 'r3'],
 'line2': ['export_r1', 'export_r2', 'export_r3'],
 'line3': ['industry_r1', 'industry_r2', 'industry_r3'],
 'line4': ['ai_r1', 'ai_r2', 'ai_r3'],
}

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

# ① 位次波动：r1 vs r3
rows = []
for ln, tags in TAGS.items():
    r1 = defaultdict(list); r3 = defaultdict(list)
    for r in load('results_bing_%s.jsonl' % tags[0]):
        if (r.get('count') or 0) > 0: r1[r['n']] = [host(u) for u in (r.get('top') or [])]
    for r in load('results_bing_%s.jsonl' % tags[2]):
        if (r.get('count') or 0) > 0: r3[r['n']] = [host(u) for u in (r.get('top') or [])]
    common = sorted(set(r1) & set(r3))
    top1_same = sum(1 for n in common if r1[n][:1] == r3[n][:1])
    top3_overlap = []
    for n in common:
        a, b = set(r1[n][:3]), set(r3[n][:3])
        top3_overlap.append(len(a & b) / 3)
    union_j = []
    for n in common:
        a, b = set(r1[n]), set(r3[n])
        union_j.append(len(a & b) / len(a | b))
    rows.append({'line': ln, 'n': len(common), 'top1_same': top1_same,
                 'top1_same_rate': round(top1_same / max(1, len(common)), 3),
                 'top3_keep': round(sum(top3_overlap) / max(1, len(top3_overlap)), 3),
                 'set_jaccard': round(sum(union_j) / max(1, len(union_j)), 3)})

# ③ 备选题
cand = json.load(open(os.path.join(OUT, 'longtail_cand.json'), encoding='utf-8'))
pages = json.load(open(os.path.join(OUT, 'pages20.json'), encoding='utf-8'))
used = set()
for p in pages:
    for q in p['qs']:
        used.add('%s:%s' % (p['line'], q['n']))
left = [c for c in cand if '%s:%s' % (c['line'], c['n']) not in used]

json.dump({'wave': rows, 'left': left}, open(os.path.join(OUT, 'geo_closeout.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

for r in rows:
    print('%s 同题 %d 条｜首位同 %d（%.0f%%）｜前3保持 %.2f｜结果集重合 %.2f' % (
        r['line'], r['n'], r['top1_same'], r['top1_same_rate'] * 100, r['top3_keep'], r['set_jaccard']))
print('未入 20 页的候选:', len(left))
for c in left[:50]:
    print('  [%s:%s] %s' % (c['line'], c['n'], c['q']))

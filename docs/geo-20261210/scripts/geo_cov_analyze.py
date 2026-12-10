import json, os, re
from collections import defaultdict
from urllib.parse import urlparse

OUT = r'F:\cc\products\_dsh_home\out\geo_bench'

LINES = {
 'line1': {'q': 'questions_v2.md', 'so': ['v2', 'v3'],
           'bing': ['r1', 'r2', 'r3', 'v2x_r1', 'v2x_r2', 'v2x_r3', 'v3_r1', 'v3_r2', 'v3_r3'],
           'ddg': ['v2', 'v2r2', 'v2r2b', 'v3']},
 'line2': {'q': 'questions_line2.md', 'so': ['export', 'export3'],
           'bing': ['export_r1', 'export_r2', 'export_r3', 'export3_r1', 'export3_r2', 'export3_r3'],
           'ddg': ['export', 'export3']},
 'line3': {'q': 'questions_line3.md', 'so': ['industry', 'industry3'],
           'bing': ['industry_r1', 'industry_r2', 'industry_r3', 'industry3_r1', 'industry3_r2', 'industry3_r3'],
           'ddg': ['industry', 'industry3']},
 'line4': {'q': 'questions_line4.md', 'so': ['ai', 'ai3'],
           'bing': ['ai_r1', 'ai_r2', 'ai_r3', 'ai3_r1', 'ai3_r2', 'ai3_r3'],
           'ddg': ['ai', 'ai3']},
}

def load(fn):
    rows = []
    p = os.path.join(OUT, fn)
    if not os.path.exists(p):
        return rows
    for line in open(p, encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except Exception:
            pass
    return rows

def qtext(fn):
    d = {}
    for line in open(os.path.join(OUT, fn), encoding='utf-8'):
        m = re.match(r'^(\d+)[.、]\s*(.+)$', line.strip())
        if m:
            d[int(m.group(1))] = m.group(2).strip()
    return d

def host(u):
    try:
        h = urlparse(u).hostname or ''
        return h.replace('www.', '').lower()
    except Exception:
        return ''

def norm_so(d):
    return d.replace('www.', '').lower()

def jac(a, b):
    A, B = set(a), set(b)
    if not A or not B:
        return None
    return round(len(A & B) / len(A | B), 3)

summary, allq = {}, {}
for ln, cfg in LINES.items():
    qs = qtext(cfg['q'])
    so, bd, dd = defaultdict(list), defaultdict(list), defaultdict(list)
    for t in cfg['so']:
        for r in load(f'results_so_{t}.jsonl'):
            if 'n' in r:
                so[r['n']].append(r)
    for t in cfg['bing']:
        for r in load(f'results_bing_{t}.jsonl'):
            if 'n' in r:
                bd[r['n']].append(r)
    for t in cfg['ddg']:
        for r in load(f'results_ddg_{t}.jsonl'):
            if 'idx' in r:
                dd[r['idx'] + 1].append(r)

    so_ok = [n for n in qs if any((r.get('count') or 0) > 0 for r in so[n])]
    new_q = [n for n in sorted(qs) if n >= 121]
    so_new_ok = [n for n in new_q if any((r.get('count') or 0) > 0 for r in so[n])]
    summary[ln] = {'q_total': len(qs), 'so_ok': len(so_ok), 'so_new_ok': len(so_new_ok),
                   'so_new_total': len(new_q),
                   'so_new_missing': [n for n in new_q if n not in so_ok]}

    for n in sorted(qs):
        def uset(rows, key):
            s = set()
            for r in rows:
                if (r.get('count') or 0) <= 0:
                    continue
                for x in (r.get(key) or []):
                    s.add(norm_so(host(x) or x) if key == 'top' and str(x).startswith('http') else norm_so(x))
            return s
        bset = uset(bd[n], 'top')
        sset = uset(so[n], 'top')
        dset = set()
        for r in dd[n]:
            if (r.get('count') or 0) > 0:
                for h in (r.get('hosts') or []):
                    dset.add(norm_so(h))
        allq[f'{ln}:{n}'] = {
            'line': ln, 'n': n, 'q': qs[n],
            'bing_n': len(bset), 'so_n': len(sset), 'ddg_n': len(dset),
            'bing_rounds': len([r for r in bd[n] if (r.get('count') or 0) > 0]),
            'jac_bd': jac(bset, dset), 'jac_bs': jac(bset, sset), 'jac_ds': jac(dset, sset),
            'is_new': n >= 121,
            'zero_engines': sum(1 for s in (bset, sset, dset) if not s),
        }

json.dump(summary, open(os.path.join(OUT, 'cov_summary.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(allq, open(os.path.join(OUT, 'q_stats.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for ln, s in summary.items():
    print(ln, '总题', s['q_total'], '| 360有效', s['so_ok'], '| 新题360', f"{s['so_new_ok']}/{s['so_new_total']}", '缺', s['so_new_missing'])
print('q_stats 条数', len(allq))

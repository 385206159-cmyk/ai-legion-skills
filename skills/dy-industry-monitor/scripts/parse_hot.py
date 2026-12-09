# -*- coding: utf-8 -*-
import json, re, io, os, datetime

BASE = os.environ.get('HOTOUT') or r'F:\cc\products\_dsh_home\out'
RAW = os.environ.get('KWIN') or r'F:\cc\products\_dsh_home\out\kw_raw.json'
OUT_MD = os.path.join(BASE, 'hot_build.md')
OUT_JSON = os.path.join(BASE, 'hot_build.json')

def likes_of(text):
    m = re.search(r'\d{1,2}:\d{2}[\s\S]{0,6}?(\d+(?:\.\d+)?)(万|亿)?', text)
    if not m:
        return 0
    n = float(m.group(1))
    if m.group(2) == '万':
        n *= 10000
    if m.group(2) == '亿':
        n *= 100000000
    return int(round(n))

def age_days(text):
    tail = text.strip().split('\n')[-1]
    if re.search(r'(分钟前|小时前|刚刚|今天|昨天)$', tail):
        return 0 if '昨天' not in tail else 1
    if re.search(r'(\d+)\s*天前$', tail):
        return int(re.search(r'(\d+)\s*天前$', tail).group(1))
    m = re.search(r'(\d+)\s*天前', text)
    if m:
        return int(m.group(1))
    m = re.search(r'(\d+)\s*周前$', tail)
    if m:
        return int(m.group(1)) * 7
    m = re.search(r'(\d+)\s*月前$', tail)
    if m:
        return int(m.group(1)) * 30
    m = re.search(r'(\d+)\s*年前$', tail)
    if m:
        return int(m.group(1)) * 365
    return 999

def title_of(text):
    t = re.sub(r'^合集\s*', '', text)
    t = re.sub(r'\d{1,2}:\d{2}', ' ', t, count=1)
    t = re.sub(r'\d+(?:\.\d+)?(?:万|亿)?', ' ', t, count=1)
    t = re.split(r'@[^\s|]+', t)[0]
    t = re.sub(r'#\S+', '', t)
    t = re.sub(r'\s+', ' ', t).strip(' |·')
    return t[:80]

data = json.load(open(RAW, encoding='utf-8'))
rows = []
for kw, rec in data.get('kw', {}).items():
    for it in rec.get('items', []):
        txt = it.get('text', '')
        lk = likes_of(txt)
        ag = age_days(txt)
        au = re.search(r'@([^\s|]+)', txt)
        rows.append({
            'kw': kw, 'id': it['id'], 'url': it['href'],
            'likes': lk, 'age_days': ag,
            'author': au.group(1) if au else '',
            'title': title_of(txt),
        })

for r in rows:
    r['hot'] = r['likes'] >= 1000 and r['age_days'] <= 7

hot = sorted([r for r in rows if r['hot']], key=lambda x: -x['likes'])
all_rows = sorted(rows, key=lambda x: -x['likes'])[:30]

json.dump({'at': datetime.datetime.now().isoformat(timespec='seconds'),
           'rows': all_rows, 'hot': hot, 'kws': list(data.get('kw', {}).keys())},
          open(OUT_JSON, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

today = datetime.date.today().isoformat()
buf = io.StringIO()
buf.write('# 建站 / 独立站 · 近 7 天爆款榜（%s）\n\n' % today)
buf.write('采集口径：抖音站内搜索，关键词 %s；只读采集标题/作者/点赞/发布时长；\n' % '、'.join(data.get('kw', {}).keys()))
buf.write('“爆款”= 点赞 ≥1000 且发布 ≤7 天。共采到 %d 条，命中 %d 条。\n\n' % (len(rows), len(hot)))
if hot:
    buf.write('| # | 点赞 | 发布 | 作者 | 标题 | 链接 |\n|---|---|---|---|---|---|\n')
    for i, r in enumerate(hot[:20], 1):
        buf.write('| %d | %d | %s | %s | %s | %s |\n' % (
            i, r['likes'], ('%d 天前' % r['age_days']) if r['age_days'] else '当天',
            r['author'], r['title'].replace('|', '/'), r['url']))
else:
    buf.write('本次没有命中“7 天内 + 点赞≥1000”的条目。\n\n')

buf.write('\n## 全量点赞前 15（不限时间，用来看题材池）\n\n| 点赞 | 发布 | 作者 | 标题 |\n|---|---|---|---|\n')
for r in all_rows[:15]:
    buf.write('| %d | %s | %s | %s |\n' % (r['likes'],
              ('%d 天前' % r['age_days']) if r['age_days'] not in (0, 999) else ('当天' if r['age_days'] == 0 else '未知'),
              r['author'], r['title'].replace('|', '/')))

open(OUT_MD, 'w', encoding='utf-8').write(buf.getvalue())
print('rows=%d hot=%d -> %s' % (len(rows), len(hot), OUT_MD))

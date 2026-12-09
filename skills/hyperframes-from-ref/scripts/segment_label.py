import sys, os, json, re, subprocess, tempfile
from rapidocr_onnxruntime import RapidOCR

FF = r'C:\Tools\ffmpeg\bin\ffmpeg.exe'
ENGINE = RapidOCR()


def grab(mp4, t, out):
    subprocess.run([FF, '-y', '-v', 'error', '-ss', f'{t:.3f}', '-i', mp4,
                    '-frames:v', '1', '-vf', 'scale=1280:-1', out], check=True)


def read_texts(img):
    res, _ = ENGINE(img)
    return res or []


def boxes(res, W, H):
    items = []
    for box, txt, score in res:
        xs = [p[0] for p in box]
        ys = [p[1] for p in box]
        w = max(xs) - min(xs)
        h = max(ys) - min(ys)
        t = (txt or '').strip()
        if not t or len(t) < 3:
            continue
        if any(ch in t for ch in '<>={}[]\\|`'):    # 代码行/源码画面
            continue
        if len(t) > 16:                              # 长句/字幕/口播
            continue
        sx = min(xs) / W
        sy = min(ys) / H
        if re.match(r'^S\d{1,3}\s?\d', t) and '-' in t:      # 我们打的镜头角标
            continue
        if re.match(r'^\d+\.\d+-\d+\.\d+s', t):                # 段落卡时间行
            continue
        if '镜' in t and re.search(r'\d', t):                  # "…12镜"
            continue
        if re.match(r'^\d{2}\s?\S{2,6}$', t) and sx > 0.62 and sy < 0.10:  # 右上角段卡
            continue
        if w * h < 2500:
            continue
        items.append({'text': t, 'x': min(xs), 'y': min(ys), 'w': w, 'h': h,
                      'area': w * h, 'cy': (min(ys) + max(ys)) / 2,
                      'sx': sx, 'sy': sy, 'h_ratio': h / H,
                      'sub': sy > 0.80 and h / H < 0.075,          # 底部小字=字幕
                      'score': round(float(score), 2)})
    return items


def merge_runs(items):
    """同一行、水平相邻的大字拼起来（竖排/断行标题，如 应用|场景）"""
    items = sorted(items, key=lambda d: (d['cy'], d['x']))
    out = []
    used = [False] * len(items)
    for i, a in enumerate(items):
        if used[i]:
            continue
        used[i] = True
        group = [a]
        for j, b in enumerate(items):
            if used[j]:
                continue
            if abs(b['cy'] - a['cy']) < 0.55 * max(a['h'], b['h']) and \
               abs(b['x'] - (a['x'] + a['w'])) < 0.45 * max(a['w'], b['w']):
                used[j] = True
                group.append(b)
                break
        if len(group) == 1:
            out.append(a)
        else:
            xs = [g['x'] for g in group]
            x2 = [g['x'] + g['w'] for g in group]
            ys = [g['y'] for g in group]
            y2 = [g['y'] + g['h'] for g in group]
            out.append({'text': ''.join(g['text'] for g in group),
                        'x': min(xs), 'y': min(ys), 'w': max(x2) - min(xs),
                        'h': max(y2) - min(ys),
                        'area': (max(x2) - min(xs)) * (max(y2) - min(ys)),
                        'cy': a['cy'], 'sx': a['sx'],
                        'sy': a['sy'], 'h_ratio': a['h_ratio'],
                        'sub': a['sub'], 'score': a['score']})
    return out


def label_segment(mp4, start, end, tmpdir, W, H):
    span = end - start
    ts = [start + span * p for p in (0.12, 0.3, 0.5, 0.7, 0.88)]
    cand = {}
    for k, t in enumerate(ts):
        img = os.path.join(tmpdir, f'{start:.2f}_{k}.png')
        grab(mp4, t, img)
        items = boxes(read_texts(img), W, H)
        items = merge_runs(items)
        for it in items:
            key = it['text']
            rec = cand.get(key)
            if rec:
                rec['hits'] += 1
                rec['area'] = max(rec['area'], round(it['area']))
                rec['h_ratio'] = max(rec['h_ratio'], round(it['h_ratio'], 3))
                rec['sub'] = rec['sub'] and it['sub']
            else:
                cand[key] = {'text': key, 'hits': 1, 'area': round(it['area']),
                             'h_ratio': round(it['h_ratio'], 3),
                             'at': round(t, 2), 'sub': it['sub'],
                             'sy': round(it['sy'], 3)}
    out = sorted(cand.values(), key=lambda d: (d['hits'], d['area']), reverse=True)
    return out[:6]


def main():
    structure = sys.argv[1]
    mp4 = sys.argv[2]
    outjson = sys.argv[3]
    segs_path = sys.argv[4] if len(sys.argv) > 4 else None

    st = json.load(open(structure, encoding='utf-8'))
    dur = st.get('duration') or st.get('probe', {}).get('duration')
    W = st.get('width') or 1920
    H = st.get('height') or 1080
    segs = None
    if segs_path and os.path.exists(segs_path):
        segs = json.load(open(segs_path, encoding='utf-8'))
    if segs and isinstance(segs, dict):
        segs = segs.get('segments') or segs.get('segs')
    if not segs:
        bounds = [0.0] + [s['start'] for s in st['shots'][len(st['shots']) // 6::len(st['shots']) // 6]][:5] + [dur]
        segs = [{'start': bounds[i], 'end': bounds[i + 1]} for i in range(len(bounds) - 1)]

    tmpdir = tempfile.mkdtemp(prefix='seglabel_')
    result = []
    for i, s in enumerate(segs, 1):
        c = label_segment(mp4, s['start'], s['end'], tmpdir, W, H)
        result.append({'id': i, 'start': round(s['start'], 2), 'end': round(s['end'], 2),
                       'candidates': c})
        print(f'SEG{i:02d} {s["start"]:7.2f}-{s["end"]:7.2f}')
        for x in c[:4]:
            print(f'    hits={x["hits"]} area={x["area"]:>6} sub={x["sub"]}  {x["text"]}')
    json.dump({'segments': result}, open(outjson, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('WROTE', outjson)


main()

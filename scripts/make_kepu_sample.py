"""AI 效率账样片流水线 v4（本地零积分 / 1080x1920 / 30fps）
edge-tts 配音 → voice_clean 房间感 → PIL 确定性逐帧 → ffmpeg 混音 → 逐句抽帧 QC
用法：& $py make_kepu.py
"""
import os, io, json, re, asyncio, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

FF = r'C:\Tools\ffmpeg\bin\ffmpeg.exe'
FP = r'C:\Tools\ffmpeg\bin\ffprobe.exe'
PY = sys.executable
OUT = r'F:\cc\products\_dsh_home\out\kepu_sample'
TMP = os.path.join(OUT, '_tmp')
VC = r'F:\cc\products\ai-legion-skills\skills\h3-digital-human\scripts\voice_clean.py'

W, H, FPS = 1080, 1920, 30
BG = (12, 14, 18)
INK = (242, 246, 250)
DIM = (142, 152, 164)
CY = (53, 208, 224)
OR = (255, 124, 64)
CARD = (20, 25, 32)
TOP, BOT = 300, 1360          # 内容腰带
CAP_Y = 1440                  # 字幕顶（避开抖音底部 UI ~430px）
_fc = {}

def F(sz, bold=True):
    k = (sz, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc' if bold else r'C:\Windows\Fonts\msyh.ttc', sz)
    return _fc[k]

def tw(d, t, f):
    b = d.textbbox((0, 0), t, font=f)
    return b[2] - b[0], b[3] - b[1]

def wrap(t, f, d, maxw):
    out, cur = [], ''
    for ch in t:
        if ch == '\n':
            out.append(cur); cur = ''; continue
        if tw(d, cur + ch, f)[0] > maxw and cur:
            out.append(cur); cur = ch
        else:
            cur += ch
    if cur: out.append(cur)
    # 行首不留标点：把行首的 ，。、；： 并回上一行
    fix = []
    for ln in out:
        if fix and ln and ln[0] in '，。、；：！？,.':
            fix[-1] += ln[0]; ln = ln[1:]
        if ln or not fix: fix.append(ln)
    return fix

def ease(p): return 1 - (1 - max(0.0, min(1.0, p)) ** 3)
def eio(p):
    p = max(0.0, min(1.0, p)); return 3 * p * p - 2 * p ** 3

BASE = None
def bg_img():
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(12 + 8 * k), int(14 + 9 * k), int(18 + 11 * k)))
    for x in range(0, W, 108): d.line([(x, 0), (x, H)], fill=(16, 19, 24))
    for y in range(0, H, 108): d.line([(0, y), (W, y)], fill=(16, 19, 24))
    return img

def cy_of(h): return max(TOP, TOP + (BOT - TOP - h) // 2)

# ---------- 版式 ----------
def paint_hook(d, spec, p):
    f, fs = F(96, True), F(46, False)
    ls = wrap(spec['text'], f, d, 880)
    subs = wrap(spec.get('sub', ''), fs, d, 860) if spec.get('sub') else []
    h = len(ls) * 126 + 36 + (len(subs) * 64 + 50 if subs else 0)
    y = cy_of(h)
    a = ease(p / 0.45)
    for i, ln in enumerate(ls):
        d.text((96, y + i * 126 + int((1 - a) * 30)), ln, font=f, fill=INK)
    ly = y + len(ls) * 126 + 26
    d.line([(96, ly), (96 + int(888 * a), ly)], fill=CY, width=7)
    if subs:
        for i, ln in enumerate(subs):
            d.text((96, ly + 46 + i * 64), ln, font=fs, fill=DIM)

def paint_rows(d, spec, p):
    ft, fr, fv = F(56, True), F(44, False), F(48, True)
    rows = spec['rows']
    tl = wrap(spec.get('title', ''), ft, d, 860) if spec.get('title') else []
    h = len(tl) * 74 + (24 if tl else 0) + len(rows) * 142
    y = cy_of(h)
    for ln in tl:
        d.text((96, y), ln, font=ft, fill=INK); y += 74
    if tl: y += 24
    for i, (lab, val) in enumerate(rows):
        a = ease((p - 0.06 - i * 0.13) / 0.26)
        if a <= 0: continue
        d.rectangle([96, y, W - 96, y + 126], fill=CARD)
        d.rectangle([96, y, 102, y + 126], fill=(40, 48, 58))
        d.text((132, y + 38), lab, font=fr, fill=DIM)
        d.text((W - 132 - tw(d, val, fv)[0], y + 34), val, font=fv,
               fill=CY if spec.get('hi_last') and i == len(rows) - 1 else INK)
        y += 142

def paint_big(d, spec, p):
    fl, fs = F(50, False), F(44, False)
    q = eio((p - 0.04) / 0.55)
    v = spec['from'] + (spec['to'] - spec['from']) * q
    txt = (f'{v:.0f}' if float(spec['to']).is_integer() else f'{v:.1f}') + spec.get('suffix', '')
    fb, fbn = F(58, True), F(210, True)
    notes = wrap(spec.get('note', ''), fs, d, 860) if spec.get('note') else []
    h = 70 + 250 + (len(notes) * 62 + 30 if notes else 0)
    y = cy_of(h)
    d.text((96, y), spec['label'], font=fb, fill=DIM)
    d.text((92, y + 82), txt, font=fbn, fill=spec.get('color', CY))
    ny = y + 82 + 250 + 10
    if notes:
        for i, ln in enumerate(notes):
            d.text((96, ny + i * 62), ln, font=fs, fill=INK)

def paint_compare(d, spec, p):
    ft, fn = F(56, True), F(42, False)
    tl = wrap(spec.get('title', ''), ft, d, 860) if spec.get('title') else []
    notes = wrap(spec.get('note', ''), fn, d, 860) if spec.get('note') else []
    h = len(tl) * 74 + (28 if tl else 0) + 360 + (len(notes) * 58 + 34 if notes else 0)
    y = cy_of(h)
    for ln in tl:
        d.text((96, y), ln, font=ft, fill=INK); y += 74
    if tl: y += 28
    for j, (lab, val, col) in enumerate([spec['left'], spec['right']]):
        th = 0.16 if j == 0 else 0.30
        a = ease((p - th) / 0.30)
        if a <= 0: continue
        x = 96 + j * 452
        d.rectangle([x, y, x + 424, y + 350], fill=CARD)
        d.rectangle([x, y, x + 424, y + 6], fill=col)
        d.text((x + 28, y + 30), lab, font=F(33, False), fill=DIM)
        for k, ln in enumerate(wrap(val, F(74, True), d, 368)):
            d.text((x + 28, y + 100 + k * 92), ln, font=F(74, True), fill=col)
    ny = y + 360
    for i, ln in enumerate(notes):
        d.text((96, ny + 20 + i * 58), ln, font=fn, fill=OR)

def paint_cross(d, spec, p):
    ft = F(56, True)
    tl = wrap(spec.get('title', ''), ft, d, 860) if spec.get('title') else []
    items = spec['items']
    h = len(tl) * 74 + (28 if tl else 0) + len(items) * 186
    y = cy_of(h)
    for ln in tl:
        d.text((96, y), ln, font=ft, fill=INK); y += 74
    if tl: y += 28
    for i, item in enumerate(items):
        a = ease((p - 0.08 - i * 0.14) / 0.26)
        if a <= 0: continue
        d.rectangle([96, y, W - 96, y + 168], fill=CARD)
        d.rectangle([96, y, 104, y + 168], fill=OR)
        for k, ln in enumerate(wrap(item, F(46, True), d, 800)):
            d.text((142, y + 40 + k * 58), ln, font=F(46, True), fill=INK)
        y += 186

def paint_end(d, spec, p):
    f, fs = F(88, True), F(44, False)
    ls = wrap(spec['text'], f, d, 880)
    lines = spec.get('lines', [])
    wlines = []
    for ln in lines:
        wlines += wrap(ln, fs, d, 860)
    h = len(ls) * 116 + 44 + len(wlines) * 62 + (40 if wlines else 0)
    y = cy_of(h)
    a = ease(p / 0.45)
    for i, ln in enumerate(ls):
        d.text((96, y + i * 116), ln, font=f, fill=INK)
    ly = y + len(ls) * 116 + 30
    d.line([(96, ly), (96 + int(888 * a), ly)], fill=CY, width=7)
    for i, ln in enumerate(wlines):
        d.text((96, ly + 50 + i * 62), ln, font=fs, fill=DIM)

PAINT = {'hook': paint_hook, 'rows': paint_rows, 'big': paint_big,
         'compare': paint_compare, 'cross': paint_cross, 'end': paint_end}

def caption(d, text, p):
    f = F(56, True)
    ls = wrap(text, f, d, 880)
    total = int(sum(len(x) for x in ls) * min(1.0, p * 2.4))
    y = CAP_Y
    shown = 0
    for ln in ls[:2]:
        s = ln[:max(0, total - shown)]
        shown += len(ln)
        if s:
            d.text((90, y), s, font=f, fill=INK)
        y += 64

def frame(spec, p, cap, gp, no_cap):
    img = BASE.copy(); d = ImageDraw.Draw(img)
    PAINT[spec['kind']](d, spec, p)
    if not no_cap: caption(d, cap, p)
    d.rectangle([0, H - 10, int(W * gp), H - 4], fill=CY)
    return img

# ---------- 语音 ----------
async def tts_line(text, path, voice, rate, pitch):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(path)

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        print('CMD FAIL', ' '.join(cmd)[:160]); print((r.stderr or '')[-600:])
    return r

def dur_of(path):
    r = run([FP, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path])
    try: return float(r.stdout.strip().splitlines()[0])
    except Exception: return 2.5

def build_voice(lines, tag, voice, rate, pitch, lead=0.55, gap=0.32):
    os.makedirs(TMP, exist_ok=True)
    lead_f = os.path.join(TMP, f'{tag}_lead.wav')
    gap_f = os.path.join(TMP, f'{tag}_gap.wav')
    for f, t in ((lead_f, lead), (gap_f, gap)):
        run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-f', 'lavfi',
             '-i', 'anullsrc=r=48000:cl=mono', '-t', str(t), '-c:a', 'pcm_s16le', f])
    wavs, starts, t = [], [], lead
    for i, ln in enumerate(lines):
        mp3 = os.path.join(TMP, f'{tag}_{i:02d}.mp3')
        wav = os.path.join(TMP, f'{tag}_{i:02d}.wav')
        asyncio.run(tts_line(ln, mp3, voice, rate, pitch))
        run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-i', mp3,
             '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s16le', wav])
        d = dur_of(wav)
        starts.append(t); t += d
        wavs.append(wav)
        if i < len(lines) - 1: t += gap
    lst = os.path.join(TMP, f'{tag}_list.txt')
    with open(lst, 'w', encoding='utf-8') as f:
        f.write("file '%s'\n" % lead_f.replace('\\', '/'))
        for i, w in enumerate(wavs):
            f.write("file '%s'\n" % w.replace('\\', '/'))
            if i < len(wavs) - 1: f.write("file '%s'\n" % gap_f.replace('\\', '/'))
    raw = os.path.join(TMP, f'{tag}_vo_raw.wav')
    run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-f', 'concat', '-safe', '0',
         '-i', lst, '-c:a', 'pcm_s16le', raw])
    clean = os.path.join(TMP, f'{tag}_vo_room.wav')
    run([PY, VC, '--in', raw, '--out', clean, '--mode', 'room'])
    return clean, starts, t

def mix_audio(vo, total, out):
    run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-i', vo,
         '-f', 'lavfi', '-i', 'anoisesrc=color=brown:amplitude=0.005:sample_rate=48000',
         '-filter_complex',
         '[0:a]volume=1.0[a0];[1:a]lowpass=900,volume=0.30[a1];'
         '[a0][a1]amix=inputs=2:duration=first:weights=1 0.12,'
         'loudnorm=I=-15:TP=-1.5:LRA=9[a]',
         '-map', '[a]', '-t', f'{total:.3f}', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', out])

def render(specs, lines, starts, total, audio, out):
    nframes = int(total * FPS)
    cmd = [FF, '-y', '-hide_banner', '-loglevel', 'error',
           '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', 'pipe:0',
           '-i', audio, '-t', f'{total:.3f}',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
           '-r', str(FPS), '-c:a', 'aac', '-b:a', '128k', '-shortest', out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for k in range(nframes):
        tt = k / FPS
        idx = 0
        for i, st in enumerate(starts):
            if tt >= st: idx = i
        nxt = starts[idx + 1] if idx + 1 < len(starts) else total
        p = (tt - starts[idx]) / max(0.4, (nxt - starts[idx]))
        gp = k / max(1, nframes - 1)
        no_cap = specs[idx]['kind'] in ('hook', 'end', 'cross')
        img = frame(specs[idx], p, lines[idx], gp, no_cap)
        buf = io.BytesIO(); img.save(buf, format='JPEG', quality=93)
        pr.stdin.write(buf.getvalue())
    pr.stdin.close()
    err = pr.stderr.read().decode('utf-8', 'replace')
    rc = pr.wait()
    print(f'{os.path.basename(out)} rc={rc} frames={nframes} dur={total:.2f}s size={os.path.getsize(out)/1e6:.2f}MB')
    if err.strip(): print(err[-400:])

def qc(path, starts, total, tag):
    r = run([FP, '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate,nb_frames:format=duration',
             '-of', 'json', path])
    print('QC_SPEC', json.dumps(json.loads(r.stdout or '{}'), ensure_ascii=False)[:320])
    r2 = run([FF, '-i', path, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'])
    m = re.findall(r'\{[^{}]*"input_i"[^{}]*\}', r2.stderr or '')
    if m:
        j = json.loads(m[-1])
        print(f"QC_LOUD I={j['input_i']} TP={j['input_tp']} LRA={j['input_lra']}")
    # 逐句中点抽帧（按 5 格一条拼图）
    mids = []
    for i, st in enumerate(starts):
        nxt = starts[i + 1] if i + 1 < len(starts) else total
        mids.append((st + nxt) / 2)
    tiles = []
    for i, mt in enumerate(mids):
        f1 = os.path.join(TMP, f'{tag}_mid{i:02d}.jpg')
        run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-ss', f'{mt:.3f}', '-i', path,
             '-frames:v', '1', '-vf', 'scale=300:533', f1])
        tiles.append(f1)
    while len(tiles) % 5: 
        f1 = os.path.join(TMP, f'{tag}_blank{len(tiles)}.jpg')
        Image.new('RGB', (300, 533), (0, 0, 0)).save(f1); tiles.append(f1)
    for gi in range(0, len(tiles), 5):
        out = path.replace('.mp4', f'_mid{gi//5}.jpg')
        lst = os.path.join(TMP, f'{tag}_tile{gi}.txt')
        with open(lst, 'w', encoding='utf-8') as f:
            for t in tiles[gi:gi + 5]: f.write("file '%s'\nduration 1\n" % t.replace('\\', '/'))
            f.write("file '%s'\n" % tiles[gi + 4].replace('\\', '/'))
        run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-f', 'concat', '-safe', '0',
             '-i', lst, '-vf', 'tile=5x1', '-frames:v', '1', out])
        print('QC_TILE', out)

# ---------- 两条片子 ----------
V1_LINES = [
 '一份报价单，业务员要磨四十分钟。',
 '一天六单，光这一项，每天占掉四个小时。',
 '按二十五块一小时算，一天一百，一个月两千二。',
 '一年下来，两万六。',
 '上了 AI，它能干的只有一段：把规格算成料和价。',
 '原来四十分钟，现在三分钟出草稿，人复核两分钟。',
 '但异形件、非标工艺，它没见过，会硬套。',
 '合同条款和付款方式，错一个字就是风险。',
 '客户临时压价，得人去谈，不是算出来的。',
 '所以先算账，再决定上不上。一年省不到一万，就先别上系统。',
]
V1_SPECS = [
 {'kind': 'hook', 'text': '一份报价单，\n业务员磨 40 分钟。', 'sub': '一天 6 单。这笔账，先算给你看。'},
 {'kind': 'rows', 'title': '先算他现在花多少', 'rows': [('单份耗时', '40 分钟'), ('一天单量', '6 单'), ('每天占人', '4 小时')]},
 {'kind': 'rows', 'title': '折成钱', 'rows': [('一小时', '25 元'), ('一天', '100 元'), ('一个月 22 天', '2200 元')], 'hi_last': True},
 {'kind': 'big', 'label': '一年下来', 'from': 0, 'to': 26400, 'suffix': ' 元', 'note': '这笔钱，养的是一个天天填单的人'},
 {'kind': 'cross', 'title': 'AI 只能砍掉中间那一段', 'items': ['理解规格：还得人讲清楚', '算料拼价：AI 出草稿', '异常复核：人再来一遍']},
 {'kind': 'compare', 'title': '同一份单，两种做法', 'left': ('人工从头做', '40 分钟', INK), 'right': ('AI 出稿 + 人复核', '5 分钟', CY), 'note': '一天 6 单：240 分钟 → 30 分钟'},
 {'kind': 'cross', 'title': '这三段，它做不了', 'items': ['异形件、非标工艺：它没见过，会硬套']},
 {'kind': 'cross', 'title': '这三段，它做不了', 'items': ['合同条款、付款方式：错一个字就是风险']},
 {'kind': 'cross', 'title': '这三段，它做不了', 'items': ['客户临时压价：得人去谈，不是算出来的']},
 {'kind': 'end', 'text': '所以先算账，\n再决定上不上。', 'lines': ['一年省不到 1 万，先别上系统。', '第一步：把报价单定成 12 个必填字段。']},
]

V2_LINES = [
 '先说三种情况，我建议你先别上 AI。',
 '第一种，这类活一个月不到五十单。',
 '系统的钱、维护的钱、改流程的那两周，加起来比人工贵。',
 '第二种，错一次要赔钱、要担责任的活。',
 '报价、合同、报关单，错一位数就是真金白银。',
 'AI 错得很像对的，你不一定看得出来。',
 '第三种，数据还在微信和 Excel 里散着。',
 '它会把三个月前的旧价格，当成现在的报出去。',
 '这三条都不是技术问题，是账没算清。',
]
V2_SPECS = [
 {'kind': 'hook', 'text': '这三种情况，\n先别上 AI。', 'sub': '不是唱反调，是这三种账算不过来。'},
 {'kind': 'big', 'label': '情况一 · 这类活一个月', 'from': 0, 'to': 50, 'suffix': ' 单以下', 'note': '低频的活，用现成工具就够，别上系统'},
 {'kind': 'rows', 'title': '你算的是这三笔', 'rows': [('系统与账号', '一笔'), ('维护与调优', '每月'), ('改流程两周', '最贵')], 'hi_last': True},
 {'kind': 'hook', 'text': '情况二：错一次\n要赔钱的活。', 'sub': '报价、合同、报关单'},
 {'kind': 'cross', 'title': '错一位数，就是真金白银', 'items': ['报价单：金额、税率、付款方式', '合同：条款、交期、违约责任', '报关单：编码、数量、原产地']},
 {'kind': 'big', 'label': 'AI 的错误率', 'from': 0, 'to': 5, 'suffix': ' % 起', 'note': '关键是：它错得很像对的，你不一定看得出来'},
 {'kind': 'hook', 'text': '情况三：数据\n还在微信里。', 'sub': '散在聊天记录和 Excel 里'},
 {'kind': 'cross', 'title': '喂进去的是旧账', 'items': ['三个月前的价格，它会当成现在的报出去', '同一个客户三个版本，它不知道用哪个']},
 {'kind': 'end', 'text': '这三条，\n都不是技术问题。', 'lines': ['是账没算清、责任没分清、数据没整理。', '这三件做完，再谈上 AI。']},
]

def one(name, lines, specs, voice, rate, pitch):
    global BASE
    BASE = bg_img()
    print('== build', name)
    vo, starts, total = build_voice(lines, name, voice, rate, pitch)
    audio = os.path.join(TMP, f'{name}_mix.wav')
    mix_audio(vo, total + 0.6, audio)
    out = os.path.join(OUT, f'{name}.mp4')
    render(specs, lines, starts, total + 0.6, audio, out)
    qc(out, starts, total + 0.6, name)
    return out

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    BASE = bg_img()
    a = one('V1_报价单算账', V1_LINES, V1_SPECS, 'zh-CN-YunjianNeural', '+6%', '-2Hz')
    b = one('V2_三种先别上AI', V2_LINES, V2_SPECS, 'zh-CN-YunjianNeural', '+6%', '-2Hz')
    print('DONE', a, b)

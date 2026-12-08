"""生动版样片：镜头运动 + 仿真界面（私信→工作台→时间对比→收口）
本机零积分：edge-tts 配音 + voice_clean + PIL 分层绘制 + 相机裁切 + ffmpeg
用法：& $py make_motion_demo.py
"""
import os, io, json, re, math, random, asyncio, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FF = r'C:\Tools\ffmpeg\bin\ffmpeg.exe'
FP = r'C:\Tools\ffmpeg\bin\ffprobe.exe'
PY = sys.executable
OUT = r'F:\cc\products\_dsh_home\out\motion_sample'
TMP = os.path.join(OUT, '_tmp')
VC = r'F:\cc\products\ai-legion-skills\skills\h3-digital-human\scripts\voice_clean.py'

W, H, FPS = 1080, 1920, 30
S = 1.5                      # 场景绘制倍率（供相机推进时保留清晰度）
CW, CH = int(W * S), int(H * S)
INK = (243, 246, 250)
DIM = (146, 156, 170)
CY = (60, 214, 232)
OR = (255, 120, 60)
CARD = (22, 27, 35)
_fc = {}

def font(sz, bold=True):
    k = (int(sz), bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc' if bold else r'C:\Windows\Fonts\msyh.ttc', int(sz * S))
    return _fc[k]

def ease(p): return 1 - (1 - max(0.0, min(1.0, p)) ** 3)
def eio(p):
    p = max(0.0, min(1.0, p)); return 3 * p * p - 2 * p ** 3

class Cv:
    def __init__(self, img):
        self.img = img; self.d = ImageDraw.Draw(img, 'RGBA'); self.tm = ImageDraw.Draw(img)
    def rect(self, x0, y0, x1, y1, fill=None, rad=0, outline=None, w=2):
        box = [x0 * S, y0 * S, x1 * S, y1 * S]
        if rad:
            self.d.rounded_rectangle(box, radius=int(rad * S), fill=fill, outline=outline, width=int(w * S))
        else:
            self.d.rectangle(box, fill=fill, outline=outline, width=int(w * S))
    def ell(self, x0, y0, x1, y1, fill=None, outline=None, w=2):
        self.d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=fill, outline=outline, width=int(w * S))
    def txt(self, xy, s, sz, fill, bold=True, anchor='la'):
        self.d.text((xy[0] * S, xy[1] * S), s, font=font(sz, bold), fill=fill, anchor=anchor)
    def ln(self, a, b, fill, w=2):
        self.d.line([a[0] * S, a[1] * S, b[0] * S, b[1] * S], fill=fill, width=max(1, int(w * S)))
    def wrap(self, s, sz, maxw, bold=True):
        f = font(sz, bold); out, cur = [], ''
        tmp = ImageDraw.Draw(self.img)
        for ch in s:
            if ch == '\n':
                out.append(cur); cur = ''; continue
            wpx = tmp.textbbox((0, 0), cur + ch, font=f)[2] / S
            if wpx > maxw and cur:
                out.append(cur); cur = ch
            else:
                cur += ch
        if cur: out.append(cur)
        fixed = []
        for ln in out:
            if fixed and ln and ln[0] in '，。、；：！？':
                fixed[-1] += ln[0]; ln = ln[1:]
            fixed.append(ln)
        return fixed

def studio_bg(glow=True):
    img = Image.new('RGB', (CW, CH), (10, 12, 16))
    d = ImageDraw.Draw(img)
    for y in range(CH):
        k = y / CH
        d.line([(0, y), (CW, y)], fill=(int(10 + 8 * k), int(12 + 9 * k), int(16 + 12 * k)))
    if glow:
        g = Image.new('RGB', (CW, CH), (0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.ellipse([CW * 0.1, CH * 0.12, CW * 0.9, CH * 0.62], fill=(16, 52, 60))
        g = g.filter(ImageFilter.GaussianBlur(220))
        img = Image.blend(img, Image.blend(img, g, 0.55), 0.0) if False else img
        img = Image.composite(Image.blend(img, g, 0.35), img, Image.new('L', (CW, CH), 0))
        img = Image.blend(img, g, 0.28)
    return img

# ---------------- 场景 A：抖音私信 ----------------
CHAT = [
    (1, 0.25, 'them', '你好，做个网站多少钱？'),
    (2, 0.10, 'them', '我们是做建材的，主要出口东南亚'),
    (2, 0.42, 'me', '这个得看栏目和语言版本'),
    (2, 0.72, 'me', '上次给你报的是独立站那版'),
]

def scene_chat(cv, beat, p, t):
    # 手机
    px0, py0, px1, py1 = 240, 210, 840, 1400
    cv.rect(px0, py0 + 14, px1, py1 + 14, fill=(0, 0, 0, 120), rad=52)
    cv.rect(px0, py0, px1, py1, fill=(26, 30, 38), rad=52, outline=(52, 60, 72), w=2)
    cv.rect(px0 + 10, py0 + 10, px1 - 10, py1 - 10, fill=(13, 15, 19), rad=44)
    sx0, sy0, sx1, sy1 = px0 + 10, py0 + 10, px1 - 10, py1 - 10
    cv.txt((sx0 + 30, sy0 + 22), '9:41', 24, DIM, False)
    cv.rect(sx0, sy0 + 66, sx1, sy0 + 168, fill=(20, 24, 31))
    cv.ell(sx0 + 26, sy0 + 88, sx0 + 78, sy0 + 140, fill=(38, 44, 56))
    cv.txt((sx0 + 52, sy0 + 114), '客', 26, DIM, True, 'mm')
    cv.txt((sx0 + 94, sy0 + 86), '建材 · 出口客户', 30, INK)
    cv.ell(sx0 + 98, sy0 + 130, sx0 + 110, sy0 + 142, fill=(70, 200, 120))
    cv.txt((sx0 + 120, sy0 + 124), '刚刚在线', 22, DIM, False)
    # 消息区
    y = sy0 + 200
    for (b, off, who, text) in CHAT:
        if beat != b: continue
        if p < off: continue
        a = ease((p - off) / 0.22)
        lines = cv.wrap(text, 32, 300, False)
        bw = max([cv.tm.textbbox((0, 0), l, font=font(32, False))[2] / S for l in lines] or [0]) + 56
        bh = 30 + len(lines) * 46
        if who == 'them':
            x0 = sx0 + 34; col = (32, 37, 47)
        else:
            x0 = sx1 - 34 - bw; col = (22, 62, 72)
        yy = y + (1 - a) * 24
        cv.rect(x0, yy, x0 + bw, yy + bh, fill=col + (int(255 * a),), rad=24)
        for i, l in enumerate(lines):
            cv.txt((x0 + 28, yy + 22 + i * 46), l, 32, INK + (int(255 * a),), False)
        y += bh + 26
    # 输入条
    cv.rect(sx0 + 30, sy1 - 120, sx1 - 30, sy1 - 44, fill=(28, 33, 42), rad=30)
    cv.txt((sx0 + 60, sy1 - 104), '发消息…', 26, (110, 120, 134), False)
    if int(t * 2) % 2 == 0:
        cv.rect(sx0 + 58, sy1 - 100, sx0 + 61, sy1 - 68, fill=CY + (200,), rad=2)

# ---------------- 场景 B：工作台 ----------------
FIELDS = [('行业', '建材'), ('渠道', '出口 · 东南亚'), ('交付物', '独立站 + 英文版')]
ROWS = [('落地页', '6 个'), ('英文版', '× 1'), ('基础 SEO', '站点地图'), ('交付周期', '7–12 工作日')]
STEPS = ['接私信', '拆需求', '备报价', '人复核']

def scene_work(cv, beat, p, t):
    # 背景网格
    for x in range(60, W, 120):
        cv.ln((x, 120), (x, 1800), (255, 255, 255, 10), 1)
    # 步骤条
    if beat <= 3:
        sx = 90
        for i, s in enumerate(STEPS):
            on = (beat == 3 and i <= 1) or (beat in (4, 5) and i <= 2) or (beat == 6 and i <= 3)
            w = 214
            cv.rect(sx + i * (w + 14), 150, sx + i * (w + 14) + w, 214, fill=(24, 29, 37) if not on else (26, 74, 84), rad=18)
            cv.ell(sx + i * (w + 14) + 26, 172, sx + i * (w + 14) + 46, 192, fill=CY if on else (70, 78, 90))
            cv.txt((sx + i * (w + 14) + 62, 172), s, 30, INK if on else DIM)
            if on and i == (1 if beat == 3 else (2 if beat in (4, 5) else 3)):
                r = 12 + 8 * math.sin(t * 6)
                cv.ell(sx + i * (w + 14) + w - 34, 186 - r / 2, sx + i * (w + 14) + w - 34 + r, 186 + r / 2, fill=(70, 220, 240, 90))
    # 左卡：需求字段
    cv.rect(90, 260, 520, 1010, fill=CARD + (235,), rad=26, outline=(44, 52, 64), w=2)
    cv.txt((122, 292), '这条私信拆出来的东西', 32, DIM, True)
    fy = 360
    for i, (k, v) in enumerate(FIELDS):
        cv.txt((122, fy), k, 28, (120, 130, 144), False)
        q = ease((p - 0.10 - i * 0.22) / 0.30) if beat >= 4 else (1 if beat == 3 and i == 0 else 0)
        if beat == 3:
            q = ease((p - 0.05) / 0.35) if i == 0 else 0
        n = int(len(v) * q)
        shown = v[:n]
        cv.txt((122, fy + 44), shown + ('▍' if q < 0.999 and beat >= 3 and int(t * 3) % 2 == 0 else ''), 40, CY if q < 0.999 else INK)
        if q >= 0.999:
            cv.ell(452, fy + 6, 484, fy + 38, fill=(34, 120, 84))
            cv.txt((468, fy + 22), '✓', 26, (200, 255, 220), True, 'mm')
        cv.rect(122, fy + 108, 486, fy + 110, fill=(255, 255, 255, 16))
        fy += 150
    # 右卡：报价单
    cv.rect(560, 260, 990, 1010, fill=CARD + (235,), rad=26, outline=(44, 52, 64), w=2)
    cv.txt((592, 292), '报价单 · 只备料，不报价', 32, DIM, True)
    ry = 366
    for i, (k, v) in enumerate(ROWS):
        a = ease((p - 0.05 - i * 0.16) / 0.24) if beat >= 5 else 0
        if a <= 0: continue
        cv.rect(592, ry, 958, ry + 92, fill=(28, 34, 43) + (int(230 * a),), rad=14)
        cv.txt((616, ry + 26), k, 30, (150, 160, 176) + (int(255 * a),), False)
        cv.txt((942, ry + 26), v, 30, INK + (int(255 * a),), True, 'ra')
        ry += 106
    cv.rect(592, 918, 958, 986, fill=(60, 44, 40), rad=14)
    cv.txt((616, 936), '价格：书面单确认', 28, OR)
    # 扫描线
    scan = 300 + (CH / S - 300) * ((t * 0.35) % 1)
    cv.rect(0, scan, W, scan + 2, fill=(80, 220, 240, 26))
    if beat == 6:
        # 人复核：印章
        a = ease((p - 0.15) / 0.35)
        sz = 1 + (1 - a) * 0.6
        cx0, cy0, cx1, cy1 = 600, 760, 960, 900
        mid = ((cx0 + cx1) / 2, (cy0 + cy1) / 2)
        cv.rect(mid[0] - (cx1 - cx0) / 2 * sz, mid[1] - 46 * sz, mid[0] + (cx1 - cx0) / 2 * sz, mid[1] + 46 * sz,
                fill=(210, 80, 60, int(40 * a)), rad=10, outline=(230, 96, 70, int(220 * a)), w=4)
        cv.txt((mid[0], mid[1]), '人工复核后发送', 32, (255, 150, 120, int(255 * a)), True, 'mm')

# ---------------- 场景 C：时间对比 ----------------
def scene_time(cv, beat, p, t):
    cv.txt((90, 360), '同一份报价，两个人干', 42, DIM, False)
    y = 520
    for i, (lab, val, mins, col) in enumerate([('人工从头做', '40 分钟', 40, OR), ('AI 出稿 + 人复核', '5 分钟', 5, CY)]):
        q = ease((p - 0.08 - i * 0.30) / 0.40) if beat >= 7 else 0
        cv.txt((90, y - 66), lab, 34, (156, 166, 180))
        cv.txt((990, y - 82), val, 46, col, True, 'ra')
        cv.rect(90, y, 990, y + 104, fill=(24, 29, 37), rad=18)
        cv.rect(90, y, 90 + 900 * (mins / 40) * q, y + 104, fill=col + (215,), rad=18)
        y += 200
    # 计时器
    a = ease((p - 0.05) / 0.5)
    mins = 40 - (40 - 5) * a if beat == 7 else 5
    txt = f'{int(mins):02d}:{int((mins % 1) * 60):02d}'
    cv.txt((90, 950), '这一单耗时', 30, (130, 140, 154), False)
    cv.txt((88, 990), txt, 116, CY)
    if beat == 8:
        for i, (k, v, col) in enumerate([('以前', '第二天才回', (150, 160, 176)), ('现在', '当天就能回', CY)]):
            a2 = ease((p - 0.10 - i * 0.16) / 0.24)
            if a2 <= 0: continue
            yy = 1010 + i * 150
            cv.rect(600, yy, 990, yy + 118, fill=(26, 32, 41) + (int(235 * a2),), rad=16)
            cv.rect(600, yy, 606, yy + 118, fill=col)
            cv.txt((628, yy + 22), k, 28, (140, 150, 166), False)
            cv.txt((628, yy + 62), v, 36, col if col != (150, 160, 176) else (200, 208, 220))
    cv.txt((90, 1300), '省下来的不是钱，是当天的回话', 28, (120, 130, 144), False)

# ---------------- 场景 D：收口 ----------------
TICKS = ['客户行业', '渠道（内销/出口）', '交付物（几个页面、几语言）', '交付周期']

def scene_end(cv, beat, p, t):
    ls = cv.wrap('先别上系统，\n先把这 12 个字段定下来。', 74, 920)
    y = 360
    for i, l in enumerate(ls):
        cv.txt((90, y + i * 104), l, 74, INK)
    y2 = y + len(ls) * 104 + 44
    cv.ln((90, y2), (90 + 900 * ease(p / 0.4), y2), CY, 6)
    for i, tk in enumerate(TICKS):
        a = ease((p - 0.12 - i * 0.14) / 0.22)
        if a <= 0: continue
        yy = y2 + 76 + i * 118
        cv.rect(90, yy, 990, yy + 96, fill=(24, 29, 37), rad=16)
        cv.ell(112, yy + 24, 164, yy + 76, fill=(34, 120, 84) if a > 0.6 else (40, 48, 60))
        cv.txt((138, yy + 50), '✓', 30, (210, 255, 226), True, 'mm')
        cv.txt((186, yy + 24), tk, 36, INK)

SCENES = {1: ('chat', None), 2: ('chat', None), 3: ('work', None), 4: ('work', None),
          5: ('work', None), 6: ('work', None), 7: ('time', None), 8: ('time', None),
          9: ('end', None), 10: ('end', None)}

def draw_scene(beat, p, t, cam):
    img = studio_bg()
    cv = Cv(img)
    kind = SCENES[beat][0]
    if kind == 'chat': scene_chat(cv, beat, p, t)
    elif kind == 'work': scene_work(cv, beat, p, t)
    elif kind == 'time': scene_time(cv, beat, p, t)
    else: scene_end(cv, beat, p, t)
    # 相机：裁切 + 缩放
    zoom = cam[0] + (cam[1] - cam[0]) * eio(p)
    cx, cy = cam[2], cam[3]
    vw = 1080 / zoom * S; vh = 1920 / zoom * S
    x0 = cx * S - vw / 2; y0 = cy * S - vh / 2
    x0 = max(0, min(CW - vw, x0)); y0 = max(0, min(CH - vh, y0))
    box = (x0, y0, x0 + vw, y0 + vh)
    img = img.crop([int(box[0]), int(box[1]), int(box[2]), int(box[3])]).resize((W, H), Image.LANCZOS)
    return img

# 每个场景的相机参数 (zoom0, zoom1, cx, cy)
CAMS = {1: (1.14, 1.26, 540, 790), 2: (1.26, 1.34, 540, 740), 3: (1.28, 1.36, 540, 620),
        4: (1.92, 2.02, 340, 640), 5: (1.92, 2.02, 760, 640), 6: (1.42, 1.50, 700, 680),
        7: (1.10, 1.20, 540, 700), 8: (1.08, 1.16, 540, 1020), 9: (1.06, 1.02, 540, 780),
        10: (1.02, 1.06, 540, 700)}

def caption(img, text, p):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 52)
    lines, cur = [], ''
    for ch in text:
        if d.textbbox((0, 0), cur + ch, font=f)[2] > 940 and cur:
            lines.append(cur); cur = ch
        else: cur += ch
    if cur: lines.append(cur)
    n = int(sum(len(x) for x in lines) * min(1, p * 2.6))
    shown = 0; y = 1470
    for ln in lines[:3]:
        s = ln[:max(0, n - shown)]; shown += len(ln)
        if s: d.text((78, y), s, font=f, fill=(246, 249, 252))
        y += 66

def grain(img, seed):
    r = random.Random(seed)
    n = Image.effect_noise((W // 2, H // 2), 26).convert('L')
    n = n.resize((W, H))
    return Image.blend(img, Image.composite(Image.new('RGB', (W, H), (255, 255, 255)), img, n.point(lambda v: int(v * 0.10))), 0.0)

# ---------------- 语音 ----------------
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
    except Exception: return 3.0

def build_voice(lines, tag, voice, rate, pitch, lead=0.5, gap=0.30):
    os.makedirs(TMP, exist_ok=True)
    lead_f = os.path.join(TMP, f'{tag}_lead.wav'); gap_f = os.path.join(TMP, f'{tag}_gap.wav')
    for f, tt in ((lead_f, lead), (gap_f, gap)):
        run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-f', 'lavfi',
             '-i', 'anullsrc=r=48000:cl=mono', '-t', str(tt), '-c:a', 'pcm_s16le', f])
    wavs, starts, t = [], [], lead
    for i, ln in enumerate(lines):
        mp3 = os.path.join(TMP, f'{tag}_{i:02d}.mp3'); wav = os.path.join(TMP, f'{tag}_{i:02d}.wav')
        asyncio.run(tts_line(ln, mp3, voice, rate, pitch))
        run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-i', mp3, '-ar', '48000', '-ac', '1',
             '-c:a', 'pcm_s16le', wav])
        starts.append(t); t += dur_of(wav); wavs.append(wav)
        if i < len(lines) - 1: t += gap
    lst = os.path.join(TMP, f'{tag}_list.txt')
    with open(lst, 'w', encoding='utf-8') as f:
        f.write("file '%s'\n" % lead_f.replace('\\', '/'))
        for i, w in enumerate(wavs):
            f.write("file '%s'\n" % w.replace('\\', '/'))
            if i < len(wavs) - 1: f.write("file '%s'\n" % gap_f.replace('\\', '/'))
    raw = os.path.join(TMP, f'{tag}_raw.wav'); clean = os.path.join(TMP, f'{tag}_room.wav')
    run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
         '-c:a', 'pcm_s16le', raw])
    run([PY, VC, '--in', raw, '--out', clean, '--mode', 'room'])
    return clean, starts, t

def mix_audio(vo, total, out):
    run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-i', vo,
         '-f', 'lavfi', '-i', 'anoisesrc=color=brown:amplitude=0.005:sample_rate=48000',
         '-filter_complex',
         '[0:a]volume=1.0[a0];[1:a]lowpass=900,volume=0.3[a1];'
         '[a0][a1]amix=inputs=2:duration=first:weights=1 0.10,loudnorm=I=-15:TP=-1.5:LRA=9[a]',
         '-map', '[a]', '-t', f'{total:.3f}', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', out])

def render(lines, starts, total, audio, out):
    n = int(total * FPS)
    cmd = [FF, '-y', '-hide_banner', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS),
           '-c:v', 'mjpeg', '-i', 'pipe:0', '-i', audio, '-t', f'{total:.3f}',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
           '-r', str(FPS), '-c:a', 'aac', '-b:a', '128k', '-shortest', out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for k in range(n):
        tt = k / FPS
        idx = 0
        for i, st in enumerate(starts):
            if tt >= st: idx = i
        nxt = starts[idx + 1] if idx + 1 < len(starts) else total
        p = (tt - starts[idx]) / max(0.5, nxt - starts[idx])
        beat = idx + 1
        frame = draw_scene(beat, p, tt, CAMS[beat])
        if beat < 10: caption(frame, lines[idx], p)
        # 转场：切镜前 2 帧轻微提亮
        frame.save(buf := io.BytesIO(), format='JPEG', quality=92)
        pr.stdin.write(buf.getvalue())
    pr.stdin.close()
    err = pr.stderr.read().decode('utf-8', 'replace'); rc = pr.wait()
    print(f'{os.path.basename(out)} rc={rc} frames={n} dur={total:.2f}s {os.path.getsize(out)/1e6:.2f}MB')
    if err.strip(): print(err[-300:])

def qc(path, starts, total, tag):
    r = run([FP, '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate,nb_frames:format=duration',
             '-of', 'json', path])
    print('QC', json.dumps(json.loads(r.stdout or '{}'), ensure_ascii=False)[:300])
    r2 = run([FF, '-i', path, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'])
    m = re.findall(r'\{[^}]*"input_i"[^}]*\}', r2.stderr or '')
    if m:
        j = json.loads(m[-1]); print(f'QC_LOUD I={j["input_i"]} TP={j["input_tp"]}')
    mids = [(st + (starts[i + 1] if i + 1 < len(starts) else total)) / 2 for i, st in enumerate(starts)]
    tiles = []
    for i, mt in enumerate(mids):
        f1 = os.path.join(TMP, f'{tag}_m{i:02d}.jpg')
        run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-ss', f'{mt:.2f}', '-i', path, '-frames:v', '1',
             '-vf', 'scale=300:533', f1])
        tiles.append(f1)
    while len(tiles) % 5:
        f1 = os.path.join(TMP, f'{tag}_b{len(tiles)}.jpg'); Image.new('RGB', (300, 533)).save(f1); tiles.append(f1)
    for gi in range(0, len(tiles), 5):
        out = path.replace('.mp4', f'_m{gi // 5}.jpg')
        lst = os.path.join(TMP, f'{tag}_t{gi}.txt')
        with open(lst, 'w', encoding='utf-8') as f:
            for t in tiles[gi:gi + 5]: f.write("file '%s'\nduration 1\n" % t.replace('\\', '/'))
            f.write("file '%s'\n" % tiles[gi + 4].replace('\\', '/'))
        run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
             '-vf', 'tile=5x1', '-frames:v', '1', out])
        print('QC_TILE', out)

LINES = [
 '这条私信，以前我们要回四十分钟。',
 '先问行业，再问卖国内还是出口，还得翻上次的报价。',
 '现在，先让 AI 把这三件事归好。',
 '行业、渠道、交付物，一个字段一个字段填进去。',
 '它不报价，只把报价要用的东西备齐。',
 '剩下的判断，还是人来做。',
 '以前四十分钟，现在五分钟。',
 '省下的不是钱，是客户当天就能收到回复。',
 '所以第一步，不是上系统。',
 '先把报价单，定成十二个必填字段。',
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    vo, starts, total = build_voice(LINES, 'motion', 'zh-CN-YunjianNeural', '+6%', '-2Hz')
    audio = os.path.join(TMP, 'mix.wav')
    mix_audio(vo, total + 0.5, audio)
    out = os.path.join(OUT, 'V3_生动版_私信到报价单.mp4')
    render(LINES, starts, total + 0.5, audio, out)
    qc(out, starts, total + 0.5, 'motion')
    print('DONE', out)


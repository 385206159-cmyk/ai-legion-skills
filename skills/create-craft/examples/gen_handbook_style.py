# -*- coding: utf-8 -*-
"""
AI 本地部署实录 · 001 —— v2「实验记录 / 技术手册」风
差异化：不用满屏暗底粒子（全网已同质化"模型味"），改用纸质 + 荧光笔 + 终端卡片 + 红章，
左对齐杂志网格，靠排版与实物感建立辨识度。

画面：代码生成（PIL 排版 + 纸纹 + 手绘笔触）
声音：edge-tts 逐句，语速按段落设计
规格：1080x1920 / 25fps / H.264 crf18 / AAC192k / -14 LUFS
"""
import os, json, asyncio, math, random, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edge_tts

W, H, FPS = 1080, 1920, 25
OUT = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(OUT, "work")
os.makedirs(WORK, exist_ok=True)
FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
FP = r"C:\Tools\ffmpeg\bin\ffprobe.exe"

# ---------- 视觉语言（定调卡） ----------
PAPER   = (244, 240, 230)
GRID    = (227, 221, 206)
INK     = (26, 26, 26)
INK2    = (92, 88, 80)
HILITE  = (215, 255, 62)     # 荧光笔
RED     = (228, 69, 58)      # 报错/印章
BLUE    = (27, 77, 255)      # 批注
BLACK   = (20, 22, 26)
GREEN   = (126, 245, 160)

F_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
F_REG  = r"C:\Windows\Fonts\msyh.ttc"
F_MONO = r"C:\Windows\Fonts\consolab.ttf"
F_MONOR= r"C:\Windows\Fonts\consola.ttf"
F_SONG = r"C:\Windows\Fonts\simsun.ttc"

M = 84  # 左右安全边

VOICE = "zh-CN-YunxiNeural"
GAP = 0.28

LINES = [
    ("这台机器，我装了三次，才跑起来。", "+6%", "hook"),
    ("第一次，显存不够，直接黑屏。", "+8%", "oom"),
    ("第二次，驱动版本不对，模型加载就失败。", "+8%", "ver"),
    ("第三次，我把量化压到 4-bit。", "+10%", "quant"),
    ("它跑起来了。", "+2%", "ok"),
    ("本地跑 AI，先算显存，再谈模型。", "+4%", "end"),
]


def sh(cmd):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr[-1200:])
    return p.stdout


async def tts():
    durs = []
    for i, (text, rate, _) in enumerate(LINES):
        mp3 = f"{WORK}/v{i}.mp3"; wav = f"{WORK}/v{i}.wav"
        await edge_tts.Communicate(text, VOICE, rate=rate).save(mp3)
        sh(f'"{FF}" -y -i "{mp3}" -ar 48000 -ac 2 "{wav}" -loglevel error')
        durs.append(float(sh(f'"{FP}" -v error -show_entries format=duration -of csv=p=0 "{wav}"').strip()))
    return durs


def build_audio(durs):
    n = len(durs)
    ins = ["-f lavfi -t 0.45 -i anullsrc=r=48000:cl=stereo"]
    for i in range(n):
        ins.append(f'-i "{WORK}/v{i}.wav"')
    for _ in range(n - 1):
        ins.append(f"-f lavfi -t {GAP} -i anullsrc=r=48000:cl=stereo")
    base = n + 1
    order = ["[0:a]"]
    for i in range(n):
        order.append(f"[{i+1}:a]")
        if i < n - 1:
            order.append(f"[{base+i}:a]")
    fc = "".join(order) + f"concat=n={len(order)}:v=0:a=1[a]"
    sh(f'"{FF}" -y ' + " ".join(ins) + f' -filter_complex "{fc}" -map "[a]" "{WORK}/raw.wav" -loglevel error')
    m = sh(f'"{FF}" -i "{WORK}/raw.wav" -af loudnorm=I=-14:TP=-1.8:LRA=9:print_format=json -f null - 2>&1')
    js = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
    sh(f'"{FF}" -y -i "{WORK}/raw.wav" -af loudnorm=I=-14:TP=-1.8:LRA=9:'
       f'measured_I={js["input_i"]}:measured_TP={js["input_tp"]}:measured_LRA={js["input_lra"]}:'
       f'measured_thresh={js["input_thresh"]}:offset={js["target_offset"]}:linear=true '
       f'-ar 48000 "{WORK}/voice.wav" -loglevel error')
    return float(sh(f'"{FP}" -v error -show_entries format=duration -of csv=p=0 "{WORK}/voice.wav"').strip())


# ---------- 素材：纸纹/噪点 ----------
rng0 = np.random.default_rng(7)
NOISE = rng0.normal(0, 7, (H, W, 1)).astype(np.float32)
PAPER_ARR = np.zeros((H, W, 3), np.float32)
PAPER_ARR[:, :] = PAPER
PAPER_ARR += NOISE

def F(path, size, idx=None):
    try:
        return ImageFont.truetype(path, size) if idx is None else ImageFont.truetype(path, size, index=idx)
    except Exception:
        return ImageFont.truetype(path, size)


def ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def base_canvas(t):
    arr = PAPER_ARR.copy()
    # 草稿纸方格
    g = 72
    for y in range(0, H, g):
        arr[y:y + 1, :, :] -= 9
    for x in range(0, W, g):
        arr[:, x:x + 1, :] -= 9
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    # 顶栏
    d.line([(M, 150), (W - M, 150)], fill=INK + (210,), width=3)
    d.text((M, 96), "AI 本地部署实录", font=F(F_BOLD, 34), fill=INK + (255,))
    d.text((M + 340, 100), "NO.001", font=F(F_MONO, 32), fill=INK2 + (255,))
    d.text((W - M - 176, 100), "2026.12.10", font=F(F_MONO, 30), fill=INK2 + (255,))
    # 页脚
    d.line([(M, H - 220), (W - M, H - 220)], fill=INK2 + (90,), width=2)
    d.text((M, H - 200), "本地部署实录 / 装到第三次才跑起来", font=F(F_REG, 26), fill=INK2 + (220,))
    d.text((W - M - 88, H - 202), "01", font=F(F_MONO, 30), fill=INK2 + (220,))
    return im


def hilite(d, x, y, w, h, prog, color=HILITE, alpha=170):
    """荧光笔：从左到右扫出，边缘不平整"""
    if prog <= 0:
        return
    ww = int(w * ease(prog))
    if ww <= 2:
        return
    ov = Image.new("RGBA", (ww, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle([0, 3, ww, h - 3], fill=color + (alpha,))
    # 笔触毛边
    for i in range(0, ww, 3):
        od.line([(i, 0), (i + 2, h)], fill=color + (alpha - 40,))
    d._image.paste(ov, (x, y), ov) if hasattr(d, "_image") else None


def text_block(img, d, x, y, lines, font, fill, spacing=1.06, prog=1.0, dy=0):
    """逐行左对齐，带向上滑入"""
    lh = int(font.size * spacing)
    for i, ln in enumerate(lines):
        a = ease((prog - i * 0.12) / 0.55)
        if a <= 0:
            continue
        off = int((1 - a) * 34) + dy
        d.text((x, y + i * lh + off), ln, font=font, fill=fill + (int(255 * a),))
    return y + len(lines) * lh


def card(img, box, radius=20, fill=BLACK, shadow=True):
    x0, y0, x1, y1 = box
    if shadow:
        sh_ = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh_).rounded_rectangle([x0 + 8, y0 + 12, x1 + 8, y1 + 14], radius,
                                              fill=(0, 0, 0, 46))
        sh_ = sh_.filter(ImageFilter.GaussianBlur(10))
        img.paste(sh_, (0, 0), sh_)
    d2 = ImageDraw.Draw(img, "RGBA")
    d2.rounded_rectangle(box, radius, fill=fill + (255,))
    return d2


def terminal(img, box, rows, prog, title="bash — 本地推理"):
    d = card(img, box)
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0, x1, y0 + 62], 20, fill=(38, 40, 46, 255))
    d.rectangle([x0, y0 + 44, x1, y0 + 62], fill=(38, 40, 46, 255))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([x0 + 24 + i * 30, y0 + 22, x0 + 42 + i * 30, y0 + 40], fill=c + (255,))
    d.text((x0 + 130, y0 + 20), title, font=F(F_REG, 24), fill=(180, 186, 196, 255))
    f_ = F(F_MONOR, 29)
    y = y0 + 96
    for i, (txt, col) in enumerate(rows):
        a = ease((prog - i * 0.14) / 0.5)
        if a <= 0:
            y += 50
            continue
        d.text((x0 + 34, y), txt, font=f_, fill=col + (int(255 * a),))
        y += 50
    return d


def stamp(img, cx, cy, text, prog, ang=-8, scale=1.0):
    if prog <= 0:
        return
    a = ease(prog)
    s = 1.15 - 0.15 * a
    lay = Image.new("RGBA", (460, 200), (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay)
    dd.rounded_rectangle([6, 6, 454, 194], 12, outline=RED + (235,), width=8)
    f_ = F(F_BOLD, 84)
    bb = dd.textbbox((0, 0), text, font=f_)
    dd.text((230 - (bb[2] - bb[0]) // 2 - bb[0], 100 - (bb[3] - bb[1]) // 2 - bb[1]),
            text, font=f_, fill=RED + (235,))
    lay = lay.resize((int(460 * s * scale), int(200 * s * scale)), Image.LANCZOS)
    if ang:
        lay = lay.rotate(ang, expand=True, resample=Image.BICUBIC)
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)


def hand_circle(img, box, prog, color=RED, width=7):
    if prog <= 0:
        return
    d = ImageDraw.Draw(img, "RGBA")
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    n = int(90 * ease(prog)) + 2
    pts = []
    rr = random.Random(11)
    for k in range(n):
        th = -1.9 + 6.0 * k / max(1, n - 1)
        j = 1 + rr.uniform(-0.035, 0.035)
        pts.append((cx + rx * j * math.cos(th), cy + ry * j * math.sin(th)))
    if len(pts) > 2:
        d.line(pts, fill=color + (235,), width=width, joint="curve")


def arrow(img, p1, p2, prog, color=BLUE, width=6):
    if prog <= 0:
        return
    d = ImageDraw.Draw(img, "RGBA")
    x1, y1 = p1; x2, y2 = p2
    a = ease(prog)
    xe, ye = x1 + (x2 - x1) * a, y1 + (y2 - y1) * a
    if abs(xe - x1) + abs(ye - y1) < 6:
        return
    d.line([(x1, y1), (xe, ye)], fill=color + (230,), width=width)
    ang = math.atan2(ye - y1, xe - x1)
    for s in (+1, -1):
        d.line([(xe, ye), (xe - 26 * math.cos(ang - s * 0.5), ye - 26 * math.sin(ang - s * 0.5))],
               fill=color + (230,), width=width)


def mono_num(d, x, y, txt, size, color, alpha=255):
    d.text((x, y), txt, font=F(F_MONO, size), fill=color + (alpha,))


# ---------- 分场景 ----------
def sc_hook(img, d, t, p):
    f = F(F_BOLD, 132)
    text_block(img, d, M, 360, ["这台机器，"], f, INK, 1.10, p)
    text_block(img, d, M, 360 + 146, ["我装了"], f, INK, 1.10, p - 0.1)
    y3 = 360 + 146 * 2
    # 第三行：荧光笔扫过
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    hp = (p - 0.42) / 0.5
    if hp > 0:
        wd = int(600 * ease(hp))
        ld.rounded_rectangle([M - 10, y3 + 18, M - 10 + wd, y3 + 152], 8, fill=HILITE + (190,))
    img.paste(lay, (0, 0), lay)
    d2 = ImageDraw.Draw(img, "RGBA")
    a3 = ease((p - 0.42) / 0.4)
    d2.text((M, y3), "三次。", font=f, fill=INK + (int(255 * a3),))
    # 手绘下划线
    d2.line([(M, y3 + 168), (M + int(560 * ease((p - 0.7) / 0.4)), y3 + 168)],
            fill=INK + (200,), width=5)
    # 右侧贴纸小票
    a4 = ease((p - 0.55) / 0.45)
    if a4 > 0:
        lay = Image.new("RGBA", (330, 210), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle([0, 0, 328, 208], 10, fill=(255, 255, 255, 245), outline=INK + (255,), width=3)
        ld.text((26, 22), "装到第三次", font=F(F_BOLD, 40), fill=INK + (255,))
        ld.text((26, 78), "才跑起来", font=F(F_BOLD, 40), fill=INK + (255,))
        ld.text((26, 146), "RTX 24G / Win11", font=F(F_MONOR, 22), fill=INK2 + (255,))
        lay = lay.rotate(4, expand=True, resample=Image.BICUBIC)
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a4)))
        img.paste(lay, (660, 1230), lay)
        arrow(img, (640, 1180), (760, 1120), (p - 0.7) / 0.3)


def sc_oom(img, d, t, p):
    text_block(img, d, M, 300, ["第一次，", "显存不够"], F(F_BOLD, 108), INK, 1.12, p)
    # 终端卡片
    a = ease((p - 0.18) / 0.5)
    if a > 0:
        dy = int((1 - a) * 60)
        box = (M, 640 + dy, W - M, 1010 + dy)
        d2 = terminal(img, box, [
            ("$ python run.py --model llama3-8b", (150, 200, 255)),
            ("loading weights ...", (170, 174, 182)),
            ("torch.OutOfMemoryError: CUDA out of memory", (255, 90, 80)),
            ("Tried to allocate 12.00 GiB", (255, 120, 110)),
            ("GPU 0: 24.00 GiB total", (150, 155, 165)),
        ], (p - 0.18) / 0.6)
        hand_circle(img, (M + 30, 880 + dy, W - M - 40, 960 + dy), (p - 0.62) / 0.4)
    # 对比条
    if p > 0.55:
        y = 1110
        d.text((M, y - 54), "要 40G  /  我只有 24G", font=F(F_BOLD, 40), fill=INK + (255,))
        # 需求条
        prog = ease((p - 0.55) / 0.4)
        d.rectangle([M, y + 6, M + int(760 * prog), y + 76], fill=INK + (255,))
        d.text((M + 14, y + 16), "需要 40G", font=F(F_BOLD, 32), fill=PAPER + (255,))
        # 实有条
        prog2 = ease((p - 0.72) / 0.4)
        d.rectangle([M, y + 100, M + int(456 * prog2), y + 170], fill=HILITE + (255,))
        d.text((M + 14, y + 108), "实有 24G", font=F(F_BOLD, 32), fill=INK + (255,))
        d.text((M + 470, y + 108), "← 差 16G", font=F(F_BOLD, 36), fill=RED + (255,))


def sc_ver(img, d, t, p):
    text_block(img, d, M, 300, ["第二次，", "驱动版本不对"], F(F_BOLD, 104), INK, 1.12, p)
    a = ease((p - 0.15) / 0.5)
    if a <= 0:
        return
    y0 = 700
    # 打印表格
    rows = [("torch 要求", "CUDA 12.4", INK), ("驱动提供", "CUDA 12.1", RED)]
    d.rectangle([M, y0, W - M, y0 + 292], outline=INK + (255,), width=4, fill=(255, 255, 255, 230))
    d.line([(M, y0 + 92), (W - M, y0 + 92)], fill=INK + (255,), width=3)
    d.line([(M + 340, y0), (M + 340, y0 + 292)], fill=INK + (255,), width=3)
    for i, (k, v, c) in enumerate(rows):
        yy = y0 + 104 + i * 96
        d.text((M + 26, yy + 10), k, font=F(F_REG, 36), fill=INK2 + (255,))
        d.text((M + 366, yy), v, font=F(F_MONO, 44), fill=c + (255,))
    d.text((M, y0 + 310), "版本对不上，加载直接退出。", font=F(F_REG, 36), fill=INK2 + (255,))
    stamp(img, W - M - 210, y0 + 372, "版本冲突", (p - 0.55) / 0.45, scale=0.72)
    arrow(img, (W - M - 336, y0 + 252), (W - M - 408, y0 + 276), (p - 0.8) / 0.2, color=RED)


def sc_quant(img, d, t, p):
    text_block(img, d, M, 300, ["第三次，"]) if False else None
    text_block(img, d, M, 300, ["第三次，我把"], F(F_BOLD, 100), INK, 1.12, p)
    # 大数字滚动 40G → 11G
    a = ease((p - 0.2) / 0.5)
    if a > 0:
        k = min(1.0, max(0.0, (p - 0.25) / 0.5))
        val = 40 - (40 - 11) * ease(k)
        d.text((M, 470), f"{val:.0f}", font=F(F_MONO, 300), fill=INK + (int(255 * a),))
        d.text((M + 400, 560), "G 显存", font=F(F_BOLD, 64), fill=INK2 + (int(255 * a),))
        # 荧光笔划 11G 处
        if p > 0.6:
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            wd = int(300 * ease((p - 0.6) / 0.3))
            ld.rounded_rectangle([M - 6, 470 + 300, M - 6 + wd, 470 + 300 + 34], 6, fill=RED + (200,))
            img.paste(lay, (0, 0), lay)
            d.text((M, 806), "4-bit 量化后", font=F(F_BOLD, 42), fill=RED + (255,))
    # 说明块
    a2 = ease((p - 0.5) / 0.4)
    if a2 > 0:
        y = 1080
        d.line([(M, y), (M, y + 210)], fill=INK + (200,), width=5)
        d.text((M + 28, y + 6), "精度换显存：", font=F(F_BOLD, 40), fill=INK + (int(255 * a2),))
        d.text((M + 28, y + 66), "先让它能跑，", font=F(F_REG, 40), fill=INK2 + (int(255 * a2),))
        d.text((M + 28, y + 122), "再谈效果好不好。", font=F(F_REG, 40), fill=INK2 + (int(255 * a2),))


def sc_ok(img, d, t, p):
    # 全屏黑终端，最后回到纸面
    back = (p - 0.72) / 0.28
    if back <= 0:
        img.paste(Image.new("RGB", (W, H), BLACK), (0, 0))
        d2 = ImageDraw.Draw(img, "RGBA")
        rows = [("$ python run.py --model llama3-8b --load-4bit", INK2),
                ("loading weights ...", (170, 174, 182)),
                (">> it works.  11.2G / 24G", GREEN)]
        y = 720
        for i, (txt, c) in enumerate(rows):
            a = ease((p - i * 0.16) / 0.45)
            if a > 0:
                d2.text((M, y + i * 74), txt, font=F(F_MONOR, 34), fill=(c if c != INK2 else (150, 155, 165)) + (int(255 * a),))
        return
    # 纸面 + 标题
    text_block(img, d, M, 560, ["它跑起来了。"], F(F_BOLD, 150), INK, 1.0, 1.0)
    d.text((M, 780), "卡了三天的第一句话", font=F(F_REG, 44), fill=INK2 + (255,))
    # 绿勾
    a = ease((p - 0.78) / 0.3)
    if a > 0:
        d.line([(M, 1000), (M + 60, 1060)], fill=(20, 150, 70, int(255 * a)), width=14)
        d.line([(M + 60, 1060), (M + 190, 900)], fill=(20, 150, 70, int(255 * a)), width=14)


def sc_end(img, d, t, p):
    text_block(img, d, M, 300, ["本地跑 AI，"], F(F_BOLD, 116), INK, 1.14, p)
    text_block(img, d, M, 300 + 132, ["先算显存，"], F(F_BOLD, 116), INK, 1.14, p - 0.08)
    y3 = 300 + 132 * 2
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    hp = (p - 0.4) / 0.45
    if hp > 0:
        ld.rounded_rectangle([M - 10, y3 + 16, M - 10 + int(760 * ease(hp)), y3 + 138], 8, fill=HILITE + (190,))
    img.paste(lay, (0, 0), lay)
    d.text((M, y3), "再谈模型。", font=F(F_BOLD, 116), fill=INK + (int(255 * ease((p - 0.4) / 0.4)),))
    # 便签
    a = ease((p - 0.12) / 0.25)
    if a > 0:
        lay = Image.new("RGBA", (610, 320), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle([0, 0, 608, 318], 6, fill=(255, 253, 243, 250), outline=(210, 200, 176, 255), width=2)
        ld.text((34, 30), "① 先看模型要多少 G", font=F(F_REG, 34), fill=INK + (255,))
        ld.text((34, 96), "② 再看卡有多少 G", font=F(F_REG, 34), fill=INK + (255,))
        ld.text((34, 162), "③ 不够就量化，别硬刚", font=F(F_REG, 34), fill=INK + (255,))
        ld.line([(34, 232), (470, 232)], fill=(210, 60, 50, 220), width=4)
        ld.text((34, 244), "佑心宁容", font=F(F_BOLD, 32), fill=INK2 + (255,))
        lay = lay.rotate(-3, expand=True, resample=Image.BICUBIC)
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
        img.paste(lay, (M, 1080), lay)


SCENES = {"hook": sc_hook, "oom": sc_oom, "ver": sc_ver, "quant": sc_quant, "ok": sc_ok, "end": sc_end}


def render_frame(t, seg, local_dur, dur, mode):
    img = base_canvas(t)
    d = ImageDraw.Draw(img, "RGBA")
    p = min(1.0, local_dur / max(0.4, dur * 0.62))
    SCENES[mode](img, d, t, p)
    # 轻微纸面抖动 / 手持感
    if mode != "ok" or p < 0.72:
        js = 1.2
        dx = random.Random(int(t * 25)).uniform(-js, js)
        dy = random.Random(int(t * 25) + 9).uniform(-js, js)
        img = img.transform(img.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), resample=Image.BICUBIC)
    return img


def main():
    print("· 配音")
    durs = asyncio.run(tts())
    total_a = build_audio(durs)
    tl, cur = [], 0.45
    for dd in durs:
        tl.append((cur, cur + dd)); cur += dd + GAP
    total = max(total_a, cur + 0.7)
    print("· 总时长", round(total, 2), [round(x, 2) for x in durs])

    n = int(total * FPS)
    proc = subprocess.Popen(
        [FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
         "-r", str(FPS), f"{WORK}/pic.mp4"],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for i in range(n):
        t = i / FPS
        seg = 0
        for k, (s, e) in enumerate(tl):
            if t >= s:
                seg = k
        img = render_frame(t, seg, t - tl[seg][0], durs[seg], LINES[seg][2])
        # 底部字幕
        d = ImageDraw.Draw(img, "RGBA")
        txt = LINES[seg][0].rstrip("。")
        fsub = F(F_BOLD, 46)
        bb = d.textbbox((0, 0), txt, font=fsub)
        tw = bb[2] - bb[0]
        bx = (W - tw) // 2 - 34
        d.rounded_rectangle([bx, 1494, bx + tw + 68, 1592], 10, fill=INK + (235,))
        d.text(((W - tw) // 2 - bb[0], 1508), txt, font=fsub, fill=(255, 255, 255, 255))
        proc.stdin.write(img.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()
    print("· 合成")
    sh(f'"{FF}" -y -i "{WORK}/pic.mp4" -i "{WORK}/voice.wav" -c:v copy -c:a aac -b:a 192k '
       f'-movflags +faststart -shortest "{OUT}/AI科普001_手册风_终版.mp4" -loglevel error')
    print(sh(f'"{FP}" -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -of json '
             f'"{OUT}/AI科普001_手册风_终版.mp4"'))


if __name__ == "__main__":
    main()

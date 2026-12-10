# -*- coding: utf-8 -*-
"""
AI 本地部署实录 · 001 —— 横屏 16:9 · 数字人 + 手册风
左：数字人照片卡（H3 口播片段，白框+胶带+投影）  右：结论大字 + 证据卡
无抖动；字幕底部居中；-14 LUFS
用法：python gen4_dh.py [hook.mp4] [end.mp4]
"""
import os, sys, json, asyncio, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edge_tts

W, H, FPS = 1920, 1080, 25
OUT = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(OUT, "work")
WORK2 = os.path.join(OUT, "work2")
REPO_VOICE = r"F:\cc\products\ai-legion-skills\skills\create-craft\assets\科普001-横屏数字人\voice.wav"
os.makedirs(WORK, exist_ok=True)
os.makedirs(WORK2, exist_ok=True)
FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
FP = r"C:\Tools\ffmpeg\bin\ffprobe.exe"

PAPER, GRID = (244, 240, 230), (227, 221, 206)
INK, INK2 = (26, 26, 26), (92, 88, 80)
HILITE, RED, BLUE = (215, 255, 62), (228, 69, 58), (27, 77, 255)
BLACK, GREEN = (20, 22, 26), (126, 245, 160)

F_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
F_REG  = r"C:\Windows\Fonts\msyh.ttc"
F_MONO = r"C:\Windows\Fonts\consolab.ttf"
F_MONOR= r"C:\Windows\Fonts\consola.ttf"

M, LX, RX, RW = 120, 120, 1010, 1780
DH_BOX = (100, 182, 700, 782)   # 数字人照片卡

VOICE = "zh-CN-YunjianNeural"
GAP = 0.28
LAG = {}
LINES = [
    ("这台机器，我装了三次。", "-6%", "hook"),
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
    d = []
    for i, (text, rate, _) in enumerate(LINES):
        await edge_tts.Communicate(text, VOICE, rate=rate, pitch="-4Hz").save(f"{WORK}/v{i}.mp3")
        sh(f'"{FF}" -y -i "{WORK}/v{i}.mp3" -ar 48000 -ac 2 "{WORK}/v{i}.wav" -loglevel error')
        d.append(float(sh(f'"{FP}" -v error -show_entries format=duration -of csv=p=0 "{WORK}/v{i}.wav"').strip()))
    return d


def build_audio(durs):
    """直接载入仓库存的成品音轨（军团成员那版 Yunxi，已 -14 LUFS），不再重新 TTS"""
    sh(f'"{FF}" -y -i "{REPO_VOICE}" -af loudnorm=I=-14:TP=-1.8:LRA=9:linear=true '
       f'-ar 48000 "{WORK}/raw.wav" -loglevel error')
    sh(f'"{FF}" -y -i "{WORK}/raw.wav" -af "adelay=450|450" -ar 48000 "{WORK}/voice.wav" -loglevel error')
    return float(sh(f'"{FP}" -v error -show_entries format=duration -of csv=p=0 "{WORK}/voice.wav"').strip())


rng0 = np.random.default_rng(7)
import matkit as mk

_DESK = mk.desk_plate(W, H, seed=11)
_PAGE = mk.paper_page(W, H, seed=5, inset=44)
_PAGE_SHADOW = mk.shadow(_PAGE, blur=30, dy=18, dx=10, opacity=120)
_GRID = mk.grid_lines((W, H), 72, alpha=20)
PAPER_ARR = np.zeros((H, W, 3), np.float32)
PAPER_ARR[:, :] = PAPER
PAPER_ARR += rng0.normal(0, 6, (H, W, 1)).astype(np.float32)


def F(p, s):
    return ImageFont.truetype(p, s)


def ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def ease_fill(p):
    """数据类元素（条形/剖面/纸带）专用：只减速、不回弹，保证"填充量 = 数值"。"""
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 2


def base_canvas():
    """桌面 + 毛边纸页 + 极淡格线：先有"纸压在桌上"的落差，再谈排版"""
    canvas = _DESK.copy()
    canvas.alpha_composite(_PAGE_SHADOW)
    canvas.alpha_composite(_PAGE)
    canvas.alpha_composite(_GRID)
    img = canvas.convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    d.line([(M, 100), (W - M, 100)], fill=INK + (215,), width=3)
    d.text((M, 52), "AI 本地部署实录", font=F(F_BOLD, 30), fill=INK + (255,))
    d.text((M + 296, 56), "NO.001", font=F(F_MONO, 26), fill=INK2 + (255,))
    d.text((W - M - 168, 56), "2026.12.10", font=F(F_MONO, 24), fill=INK2 + (255,))
    d.line([(M, 986), (W - M, 986)], fill=INK2 + (90,), width=2)
    d.text((M, 996), "本地部署实录 / 装到第三次才跑起来", font=F(F_REG, 22), fill=INK2 + (220,))
    d.text((W - M - 60, 994), "01", font=F(F_MONO, 24), fill=INK2 + (220,))
    return img


def text_block(d, x, y, lines, font, fill, spacing=1.10, prog=1.0):
    lh = int(font.size * spacing)
    for i, ln in enumerate(lines):
        a = max(0.0, min(1.0, ease((prog - i * 0.12) / 0.55)))
        if a <= 0:
            continue
        d.text((x, y + i * lh + int((1 - a) * 30)), ln, font=font, fill=fill + (int(255 * a),))
    return y + len(lines) * lh


_PROP = {}


def _paper_prop(w, h, base=(250, 247, 236), seed=31, rough=3):
    """一张带毛边的小纸片（可缓存）：纸纹 + 手撕边 + 极轻旋转"""
    key = ("pp", w, h, base, seed)
    lay = _PROP.get(key)
    if lay is None:
        tex = mk.paper_texture(w, h, base=base, seed=seed, grain=2.2, fiber=2.0).astype(np.uint8)
        lay = Image.fromarray(tex).convert("RGBA")
        lay.putalpha(mk._deckle_mask(w, h, inset=4, rough=rough, seed=seed + 2))
        lay = lay.rotate(-0.8, expand=True, resample=Image.BICUBIC)
        _PROP[key] = lay
    return lay


def _drop(img, lay, x, y, opacity=90, blur=10):
    """统一右下投影 + 贴上去"""
    sh = mk.shadow(lay, blur=blur, dy=7, dx=5, opacity=opacity)
    img.paste(sh, (x, y), sh)
    img.paste(lay, (x, y), lay)


def hilite_bar(img, x, y, w, h, prog, color=HILITE, alpha=185):
    """荧光笔：两端收笔 + 叠色不均（不再用纯色圆角块）"""
    if prog <= 0:
        return
    key = ("mk", w, h)
    m = _PROP.get(key)
    if m is None:
        m = mk.marker(w, height=h, color=color, angle=-0.5, seed=41)
        _PROP[key] = m
    ww = min(w, int(w * ease_fill(prog)))
    if ww <= 6:
        return
    lay = m.crop((0, 0, min(ww, m.width), m.height))
    img.paste(lay, (x, y), lay)


def strip(img, x, y, w, h, prog, base, label, font, text_fill):
    """纸带：一条撕边小纸条 + 右下投影（替代纯色方块条形图）"""
    ww = min(w, int(w * ease_fill(prog)))
    if ww < 10:
        return
    lay = _paper_prop(ww, h, base=base, seed=x + y + w)
    _drop(img, lay, x, y, 78, 8)
    d = ImageDraw.Draw(img, "RGBA")
    d.text((x + 28, y + h // 2 - font.size // 2 - 2), label, font=font, fill=text_fill + (240,))


def hatch(img, box, prog, color=(24, 120, 80), step=9, width=3):
    """斜线剖面填充：显存条里"已占用"的部分，比纯色块更像实验记录里的手绘格"""
    x0, y0, x1, y1 = box
    ww = min(x1 - x0, int((x1 - x0) * ease_fill(prog)))
    if ww < 4:
        return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay)
    for xx in range(x0, x0 + ww + 30, step):
        dd.line([(xx, y1), (xx + (y1 - y0), y0)], fill=color + (150,), width=width)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rectangle([x0, y0, x0 + ww, y1], fill=255)
    lay.putalpha(Image.composite(lay.getchannel("A"), Image.new("L", img.size, 0), mask))
    img.paste(lay, (0, 0), lay)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([x0, y0, x0 + ww, y1], outline=color + (120,), width=1)


def tag(img, x, y, w, h, text, font, prog, base=(252, 232, 228), fill=(190, 44, 36), seed=57):
    """红纸标签：撕边 + 微转 + 投影（替代圆角色块）"""
    a = ease(prog)
    if a <= 0:
        return
    key = ("tag", w, h, text)
    lay = _PROP.get(key)
    if lay is None:
        tex = mk.paper_texture(w, h, base=base, seed=seed, grain=2.0, fiber=1.8).astype(np.uint8)
        lay = Image.fromarray(tex).convert("RGBA")
        lay.putalpha(mk._deckle_mask(w, h, inset=5, rough=4, seed=seed + 1))
        lay = lay.rotate(-1.6, expand=True, resample=Image.BICUBIC)
        dd = ImageDraw.Draw(lay, "RGBA")
        bb = dd.textbbox((0, 0), text, font=font)
        dd.text(((lay.width - (bb[2] - bb[0])) // 2 - bb[0], (lay.height - (bb[3] - bb[1])) // 2 - bb[1]),
                text, font=font, fill=fill + (250,))
        _PROP[key] = lay
    lay = lay.copy()
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    _drop(img, lay, x, y, 95, 9)


def card(img, box, radius=20, fill=BLACK):
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([x0 + 6, y0 + 10, x1 + 6, y1 + 12], radius, fill=(0, 0, 0, 44))
    img.paste(lay.filter(ImageFilter.GaussianBlur(9)), (0, 0), lay.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(box, radius, fill=fill + (255,))
    return d


def terminal(img, box, rows, prog, title="bash — 本地推理"):
    d = card(img, box)
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0, x1, y0 + 58], 20, fill=(38, 40, 46, 255))
    d.rectangle([x0, y0 + 42, x1, y0 + 58], fill=(38, 40, 46, 255))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([x0 + 22 + i * 28, y0 + 21, x0 + 38 + i * 28, y0 + 37], fill=c + (255,))
    d.text((x0 + 120, y0 + 18), title, font=F(F_REG, 22), fill=(180, 186, 196, 255))
    y = y0 + 88
    for i, (txt, col) in enumerate(rows):
        a = ease((prog - i * 0.14) / 0.5)
        if a > 0:
            d.text((x0 + 30, y), txt, font=F(F_MONOR, 24), fill=col + (int(255 * a),))
        y += 48
    return d


def stamp(img, cx, cy, text, prog, ang=-8, scale=1.0):
    """红章：真章面（双框 + 油墨按噪声缺失），落章时缩放回弹"""
    if prog <= 0:
        return
    a = ease(prog)
    key = ("stamp", text, int(scale * 20))
    base = _PROP.get(key)
    if base is None:
        base = mk.stamp(text, size=int(340 * scale), angle=ang)
        _PROP[key] = base
    s = 1.18 - 0.18 * a
    lay = base.resize((int(base.width * s), int(base.height * s)), Image.LANCZOS)
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)


def hand_circle(img, box, prog, color=RED, width=7):
    if prog <= 0:
        return
    d = ImageDraw.Draw(img, "RGBA")
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    rnd = random.Random(11)
    n = int(90 * ease(prog)) + 2
    pts = []
    for k in range(n):
        th = -1.9 + 6.0 * k / max(1, n - 1)
        j = 1 + rnd.uniform(-0.035, 0.035)
        pts.append((cx + rx * j * math.cos(th), cy + ry * j * math.sin(th)))
    if len(pts) > 2:
        d.line(pts, fill=color + (235,), width=width, joint="curve")


def arrow(img, p1, p2, prog, color=BLUE, width=6):
    if prog <= 0:
        return
    d = ImageDraw.Draw(img, "RGBA")
    x1, y1 = p1
    x2, y2 = p2
    a = ease(prog)
    xe, ye = x1 + (x2 - x1) * a, y1 + (y2 - y1) * a
    d.line([(x1, y1), (xe, ye)], fill=color + (230,), width=width)
    ang = math.atan2(ye - y1, xe - x1)
    for s in (+1, -1):
        d.line([(xe, ye), (xe - 26 * math.cos(ang - s * 0.5), ye - 26 * math.sin(ang - s * 0.5))],
               fill=color + (230,), width=width)


# ---------- 数字人照片卡 ----------
def dh_card(img, frame_img, prog, label="口播 · 第 001 期"):
    if prog <= 0 or frame_img is None:
        return
    x0, y0, x1, y1 = DH_BOX
    a = ease(prog)
    dy = int((1 - a) * 40)
    w, h = x1 - x0, y1 - y0
    lay = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    ph = frame_img.convert("RGB").resize((w - 28, h - 28), Image.LANCZOS)
    lay.paste(ph, (14, 14))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rectangle([0, 0, w, h], fill=int(255 * a))
    # 投影
    shd = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shd).rectangle([x0 + 10, y0 + 14 + dy, x1 + 10, y1 + 14 + dy], fill=(0, 0, 0, 60))
    img.paste(shd.filter(ImageFilter.GaussianBlur(12)), (0, 0), shd.filter(ImageFilter.GaussianBlur(12)))
    img.paste(lay, (x0, y0 + dy), mask)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([x0, y0 + dy, x1, y1 + dy], outline=(255, 255, 255, int(255 * a)), width=2)
    # 胶带
    if a > 0.5:
        tw, th = 150, 44
        tape = Image.new("RGBA", (tw, th), (250, 246, 225, 210))
        ImageDraw.Draw(tape).rectangle([0, 0, tw - 1, th - 1], outline=(210, 200, 172, 200), width=1)
        tape = tape.rotate(-4, expand=True, resample=Image.BICUBIC)
        tape.putalpha(tape.getchannel("A").point(lambda v: int(v * min(1, (a - 0.5) * 2))))
        img.paste(tape, (x0 + w // 2 - tape.width // 2, y0 + dy - 26), tape)
    d.text((x0, y1 + dy + 22), label, font=F(F_REG, 24), fill=INK2 + (int(230 * a),))


# ---------- 场景 ----------
def draw_x(d, cx, cy, s=22, color=RED, w=7):
    d.line([(cx - s, cy - s), (cx + s, cy + s)], fill=color + (240,), width=w)
    d.line([(cx - s, cy + s), (cx + s, cy - s)], fill=color + (240,), width=w)


def draw_check(d, cx, cy, s=22, color=(20, 150, 70), w=7):
    d.line([(cx - s, cy), (cx - s * 0.25, cy + s * 0.8)], fill=color + (240,), width=w)
    d.line([(cx - s * 0.25, cy + s * 0.8), (cx + s, cy - s * 0.9)], fill=color + (240,), width=w)


def sc_hook(img, d, t, p, dh=None):
    text_block(d, RX, 196, ["这台机器，"], F(F_BOLD, 84), INK, 1.16, p)
    text_block(d, RX, 196 + 100, ["我装了"], F(F_BOLD, 84), INK, 1.16, p - 0.08)
    y3 = 196 + 200
    hilite_bar(img, RX - 12, y3 + 12, 330, 92, (p - 0.42) / 0.45)
    ImageDraw.Draw(img, "RGBA").text((RX, y3), "三次。", font=F(F_BOLD, 84), fill=INK + (int(255 * ease((p - 0.4) / 0.4)),))
    rows = [("① 显存不够", "x", RED), ("② 驱动版本不对", "x", RED), ("③ 压到 4-bit", "v", (20, 150, 70))]
    for i, (txt, mk, col) in enumerate(rows):
        k = ease((p - 0.45 - i * 0.14) / 0.35)
        if k <= 0:
            continue
        yy = y3 + 150 + i * 92
        d.text((RX + 6, yy), txt, font=F(F_BOLD, 40), fill=INK + (int(255 * k),))
        if mk == "x":
            draw_x(d, RW - 40, yy + 26, 20, (228, 69, 58) if k > 0 else RED)
        else:
            draw_check(d, RW - 42, yy + 24, 20, (20, 150, 70))
    dh_card(img, dh, min(1.0, max(0.0, (t - 0.10) / 0.34)))   # 开场就入镜，不等口播


def sc_oom(img, d, t, p, dh=None):
    text_block(d, LX, 240, ["第一次，"], F(F_BOLD, 92), INK, 1.14, p)
    text_block(d, LX, 240 + 112, ["显存不够"], F(F_BOLD, 92), INK, 1.14, p - 0.08)
    text_block(d, LX, 500, ["24G 的卡，", "去跑 40G 的模型。"], F(F_REG, 38), INK2, 1.45, p - 0.35)
    a = ease((p - 0.18) / 0.5)
    if a > 0:
        dy = int((1 - a) * 50)
        terminal(img, (RX, 240 + dy, RW, 560 + dy), [
            ("$ python run.py --model llama3-8b", (150, 200, 255)),
            ("loading weights ...", (170, 174, 182)),
            ("torch.OutOfMemoryError: CUDA out of memory", (255, 90, 80)),
        ], (p - 0.18) / 0.65)
        d.rectangle([RX + 26, 456 + dy, RW - 34, 461 + dy], fill=(255, 90, 80, 210))
    if p > 0.55:
        y = 660
        d.text((RX, y - 56), "要 40G  /  我只有 24G", font=F(F_BOLD, 38), fill=INK + (255,))
        strip(img, RX, y + 6, 700, 62, (p - 0.55) / 0.4, (38, 40, 46), "需要 40G",
              F(F_BOLD, 30), (247, 243, 232))
        strip(img, RX, y + 88, 420, 62, (p - 0.70) / 0.4, (232, 250, 150), "实有 24G",
              F(F_BOLD, 30), INK)
        if p > 0.86:
            # 缺口的 16G：虚线夹住，红笔手写
            d = ImageDraw.Draw(img, "RGBA")
            k = ease((p - 0.86) / 0.3)
            for xx in range(int(RX + 438 + (700 - 420) * (1 - k)), RX + 700, 16):
                d.line([(xx, y + 96), (xx + 8, y + 96)], fill=RED + (200,), width=3)
                d.line([(xx, y + 142), (xx + 8, y + 142)], fill=RED + (200,), width=3)
            d.text((RX + 452, y + 96), "← 差 16G", font=F(F_BOLD, 34), fill=RED + (245,))


def sc_ver(img, d, t, p, dh=None):
    text_block(d, LX, 210, ["第二次，"], F(F_BOLD, 92), INK, 1.14, p)
    text_block(d, LX, 210 + 112, ["驱动版本不对"], F(F_BOLD, 92), INK, 1.14, p - 0.08)
    text_block(d, LX, 470, ["版本对不上，", "加载直接退出。"], F(F_REG, 38), INK2, 1.45, p - 0.4)
    if ease((p - 0.15) / 0.5) <= 0:
        return
    x0, y0, x1 = RX, 216, RW
    hh = 330
    # 一张真纸表（毛边 + 投影），而不是白底方框
    sheet = _paper_prop(x1 - x0 + 60, hh + 64, base=(252, 250, 242), seed=63, rough=5)
    _drop(img, sheet, x0 - 28, y0 - 30, 95, 12)
    d = ImageDraw.Draw(img, "RGBA")
    d.text((x0 + 26, y0 + 34), "环境检查", font=F(F_BOLD, 28), fill=INK2 + (255,))
    d.text((x0 + 410, y0 + 34), "实测", font=F(F_BOLD, 28), fill=INK2 + (255,))
    d.line([(x0, y0 + 96), (x1, y0 + 96)], fill=INK + (255,), width=4)
    d.line([(x0 + 380, y0 + 4), (x0 + 380, y0 + hh - 4)], fill=INK + (255,), width=4)
    for i, (k, v, c) in enumerate([("torch 要求", "CUDA 12.4", INK), ("驱动提供", "CUDA 12.1", RED)]):
        yy = y0 + 110 + i * 104
        d.text((x0 + 30, yy + 14), k, font=F(F_BOLD, 40), fill=INK2 + (255,))
        d.text((x0 + 410, yy), v, font=F(F_MONO, 58), fill=c + (255,))
    if p > 0.42:
        d.line([(x0 + 30, y0 + hh + 26), (x0 + 330, y0 + hh + 26)], fill=(210, 60, 50, 230), width=5)
        d.text((x0 + 30, y0 + hh + 36), "版本不一致 → 加载直接失败", font=F(F_REG, 30), fill=RED + (235,))
    stamp(img, RW - 200, 742, "版本冲突", (p - 0.5) / 0.4, scale=0.7)
    arrow(img, (RW - 340, 700), (RW - 470, 640), (p - 0.72) / 0.28, color=RED)


def sc_quant(img, d, t, p, dh=None):
    text_block(d, LX, 210, ["第三次，"], F(F_BOLD, 92), INK, 1.14, p)
    text_block(d, LX, 210 + 112, ["压到 4-bit"], F(F_BOLD, 92), INK, 1.14, p - 0.08)
    text_block(d, LX, 520, ["精度换显存：", "先让它能跑，", "再谈效果。"], F(F_REG, 36), INK2, 1.5, p - 0.42)
    a = ease((p - 0.2) / 0.45)
    if a <= 0:
        return
    val = 40 - (40 - 11) * ease(min(1.0, max(0.0, (p - 0.22) / 0.5)))
    d.text((RX, 190), f"{val:.0f}", font=F(F_MONO, 300), fill=INK + (int(255 * a),))
    wnum = d.textlength(f"{val:.0f}", font=F(F_MONO, 300))
    d.text((RX + wnum + 28, 350), "G 显存", font=F(F_BOLD, 60), fill=INK2 + (int(255 * a),))
    # 显存条：手绘框 + 斜线剖面，像实验记录里画的一条
    by = 560
    bar_w = RW - RX
    d.text((RX, by - 46), "单卡 24G", font=F(F_REG, 26), fill=INK2 + (255,))
    d.rectangle([RX, by, RX + bar_w, by + 44], outline=INK + (255,), width=3)
    d.rectangle([RX + 4, by + 4, RX + bar_w - 4, by + 40], outline=INK + (70,), width=1)
    hatch(img, (RX + 4, by + 4, RX + bar_w - 4, by + 40), max(0.0, min(1.0, (p - 0.25) / 0.40)) * min(1.0, val / 24.0), (24, 120, 80), step=12, width=4)
    if p > 0.62:
        tag(img, RX - 12, by + 70, 372, 74, "4-bit 量化后 11G", F(F_BOLD, 34), (p - 0.62) / 0.3)


def sc_ok(img, d, t, p, dh=None):
    if (p - 0.7) / 0.3 <= 0:
        img.paste(Image.new("RGB", (W, H), BLACK), (0, 0))
        d2 = ImageDraw.Draw(img, "RGBA")
        # 终端窗口：深灰面板 + 顶栏 + 三个灯 + 标题，别让字飘在黑底上
        pa = ease((p - 0.0) / 0.30)
        if pa > 0:
            bx0, by0, bx1, by1 = 150, 300, 1760, 780
            d2.rounded_rectangle([bx0, by0, bx1, by1], 12, fill=(26, 27, 30, int(255 * pa)),
                                 outline=(70, 72, 78, int(200 * pa)), width=2)
            d2.rounded_rectangle([bx0, by0, bx1, by0 + 52], 12, fill=(38, 39, 43, int(255 * pa)))
            for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
                d2.ellipse([bx0 + 22 + i * 26, by0 + 20, bx0 + 36 + i * 26, by0 + 34], fill=c + (int(255 * pa),))
            d2.text((bx0 + 110, by0 + 12), "bash — 本地推理", font=F(F_REG, 24), fill=(170, 172, 180, int(255 * pa)))
        rows = [("$ python run.py --model llama3-8b --load-4bit", (150, 155, 165)),
                ("loading weights ...", (170, 174, 182)),
                (">> it works.   11.2G / 24G", GREEN)]
        for i, (txt, c) in enumerate(rows):
            a = ease((p - i * 0.08) / 0.25)
            if a > 0:
                d2.text((200, 420 + i * 92), txt, font=F(F_MONOR, 38), fill=c + (int(255 * a),))
        # 最后一行后面的闪烁光标
        if p > 0.30 and int(t * 2.4) % 2 == 0:
            d2.rectangle([200 + 620, 604, 200 + 640, 646], fill=(140, 200, 150, 210))
        # 底部显存状态条：24G 里占了 11.2G
        if p > 0.45:
            sa = ease((p - 0.45) / 0.2)
            d2.rectangle([200, 700, 900, 716], outline=(90, 94, 100, int(220 * sa)), width=1)
            d2.rectangle([201, 701, 201 + int(698 * 11.2 / 24), 715], fill=(39, 201, 63, int(200 * sa)))
            d2.text((918, 694), "VRAM 11.2G / 24G", font=F(F_MONOR, 22), fill=(140, 146, 156, int(230 * sa)))
        return
    text_block(d, LX, 380, ["它跑起来了。"], F(F_BOLD, 150), INK, 1.0, 1.0)
    text_block(d, LX, 600, ["卡了三天的第一句话"], F(F_REG, 44), INK2, 1.0, 1.0)
    a = ease((p - 0.76) / 0.25)
    if a > 0:
        d.line([(LX, 790), (LX + 64, 856)], fill=(20, 150, 70, int(255 * a)), width=14)
        d.line([(LX + 64, 856), (LX + 200, 694)], fill=(20, 150, 70, int(255 * a)), width=14)
        # 右侧：钉在纸上的"运行小票"，把终端结果留成可核对的凭证
        ta = ease((p - 0.80) / 0.2)
        if ta > 0:
            tw_, th_ = 640, 300
            tick = _paper_prop(tw_, th_, base=(252, 250, 242), seed=909, rough=4)
            _drop(img, tick, 1050, 250, 96, 18)
            tick.putalpha(tick.getchannel("A").point(lambda v: int(v * ta)))
            img.paste(tick, (1050, 250), tick)
            d3 = ImageDraw.Draw(img, "RGBA")
            aa = int(255 * ta)
            d3.text((1050 + 34, 250 + 26), "RUN LOG  /  25s", font=F(F_MONO, 22), fill=(120, 116, 108, aa))
            d3.line([(1050 + 34, 250 + 66), (1050 + tw_ - 34, 250 + 66)], fill=(180, 176, 166, aa), width=2)
            rows = [("$ run.py --load-4bit", (60, 58, 54)),
                    ("loading weights ...", (120, 116, 108)),
                    (">> it works.  11.2G / 24G", (24, 130, 70))]
            for i, (tx, c) in enumerate(rows):
                d3.text((1050 + 34, 250 + 88 + i * 52), tx, font=F(F_MONOR, 26), fill=c + (aa,))
            d3.line([(1050 + 34, 250 + 258), (1050 + tw_ - 34, 250 + 258)],
                    fill=(180, 176, 166, aa), width=2)
            d3.text((1050 + 34, 250 + 262), "24G 卡｜4-bit｜显存 11.2G", font=F(F_REG, 20), fill=(120, 116, 108, aa))
        return


def sc_end(img, d, t, p, dh=None):
    text_block(d, RX, 260, ["本地跑 AI，"], F(F_BOLD, 84), INK, 1.18, p)
    text_block(d, RX, 260 + 104, ["先算显存，"], F(F_BOLD, 84), INK, 1.18, p - 0.07)
    y3 = 260 + 208
    hilite_bar(img, RX - 12, y3 + 12, 400, 92, (p - 0.4) / 0.45)
    d.text((RX, y3), "再谈模型。", font=F(F_BOLD, 84), fill=INK + (int(255 * ease((p - 0.4) / 0.4)),))
    a = ease((p - 0.14) / 0.28)
    if a > 0:
        lay = Image.new("RGBA", (560, 226), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle([0, 0, 558, 224], 8, fill=(255, 253, 243, 250), outline=(208, 198, 174, 255), width=2)
        ld.text((32, 20), "① 先看模型要多少 G", font=F(F_REG, 30), fill=INK + (255,))
        ld.text((32, 72), "② 再看卡有多少 G", font=F(F_REG, 30), fill=INK + (255,))
        ld.text((32, 124), "③ 不够就量化", font=F(F_REG, 30), fill=INK + (255,))
        ld.line([(32, 182), (392, 182)], fill=(210, 60, 50, 220), width=4)
        ld.text((32, 188), "佑心宁容", font=F(F_BOLD, 26), fill=INK2 + (255,))
        lay = lay.rotate(-3, expand=True, resample=Image.BICUBIC)
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
        img.paste(lay, (RX + 20, 592), lay)
    dh_card(img, dh, 1.0)   # 收口切镜，卡片直接到位


SCENES = {"hook": sc_hook, "oom": sc_oom, "ver": sc_ver, "quant": sc_quant, "ok": sc_ok, "end": sc_end}


def extract_frames(mp4, n):
    """把数字人片段解码成 n 帧 768x768（裁掉两侧补边，保留头顶留白）"""
    if not mp4 or not os.path.exists(mp4):
        return None
    raw = subprocess.run([FF, "-v", "error", "-i", mp4, "-vf", "scale=768:768", "-pix_fmt", "rgb24",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    fs = len(raw) // (768 * 768 * 3)
    out = []
    for i in range(n):
        k = min(fs - 1, int(i * fs / max(1, n)))
        buf = raw[k * 768 * 768 * 3:(k + 1) * 768 * 768 * 3]
        im = Image.frombytes("RGB", (768, 768), buf)
        # 首帧自带真实头顶留白（原图直切），不再补边/不裁头顶：整帧放进拍立得白卡
        sc = 704
        bg = Image.new("RGB", (768, 768), (252, 250, 244))
        bg.paste(im.resize((sc, sc), Image.LANCZOS), ((768 - sc) // 2, 34))
        out.append(bg)
    return out


def main():
    hook_mp4 = sys.argv[1] if len(sys.argv) > 1 else ""
    end_mp4 = sys.argv[2] if len(sys.argv) > 2 else ""
    LAG.clear()
    lg = os.path.join(WORK2, "lag.json")
    if os.path.exists(lg):
        LAG.update(json.load(open(lg, encoding="utf-8")))
        print("· 口型补偿帧", LAG)
    print("· 配音（仓库存音轨）")
    durs = json.load(open(os.path.join(WORK2, "durs.json")))
    total_a = build_audio(durs)
    # 音轨是成品：按检测到的真实句子边界定时间线（原音已含段间停顿，故 GAP=0）
    ST = [0.68, 3.45, 7.32, 11.90, 15.56, 17.73]
    EN = ST[1:] + [21.83]
    tl = [(s + 0.45, e + 0.45) for s, e in zip(ST, EN)]
    durs = [e - s for s, e in tl]
    cur = tl[-1][1]
    total = max(total_a, cur + 0.7)
    print("· 时长", round(total, 2))

    n = int(total * FPS)
    hook_frames = extract_frames(hook_mp4, int(durs[0] * FPS) + 30)
    end_frames = extract_frames(end_mp4, int(durs[5] * FPS) + 30)

    fdir = os.path.join(WORK, "frames")
    if os.path.isdir(fdir):
        for f in os.listdir(fdir):
            os.remove(os.path.join(fdir, f))
    os.makedirs(fdir, exist_ok=True)
    for i in range(n):
        t = i / FPS
        seg = 0
        for k, (s, e) in enumerate(tl):
            if t >= s:
                seg = k
        mode = LINES[seg][2]
        img = base_canvas()
        d = ImageDraw.Draw(img, "RGBA")
        p = min(1.0, (t - tl[seg][0]) / max(0.4, durs[seg] * 0.62))
        dh = None
        if mode == "hook" and hook_frames:
            fi = int((t - tl[seg][0]) * FPS) - LAG.get("hook", 0)
            fi = max(0, min(len(hook_frames) - 1, fi))
            dh = hook_frames[fi]
        elif mode == "end" and end_frames:
            fi = int((t - tl[seg][0]) * FPS) - LAG.get("end", 0)
            fi = max(0, min(len(end_frames) - 1, fi))
            dh = end_frames[fi]
        SCENES[mode](img, d, t, p, dh)
        d = ImageDraw.Draw(img, "RGBA")
        txt = LINES[seg][0].rstrip("。")
        fsub = F(F_BOLD, 44)
        bb = d.textbbox((0, 0), txt, font=fsub)
        tw = bb[2] - bb[0]
        bx = (W - tw) // 2 - 32
        d.rounded_rectangle([bx, 846, bx + tw + 64, 940], 10, fill=INK + (232,))
        d.text(((W - tw) // 2 - bb[0], 858), txt, font=fsub, fill=(255, 255, 255, 255))
        img.convert("RGB").save(os.path.join(fdir, f"f{i:05d}.png"), compress_level=1)
    print("· 帧序列", n, "→ 编码")
    sh(f'"{FF}" -y -framerate {FPS} -i "{fdir}/f%05d.png" -c:v libx264 -preset medium -crf 18 '
       f'-pix_fmt yuv420p -r {FPS} "{WORK}/pic_dh.mp4" -loglevel error')
    print("· 合成")
    sh(f'"{FF}" -y -i "{WORK}/pic_dh.mp4" -i "{WORK}/voice.wav" -c:v copy -c:a aac -b:a 192k '
       f'-movflags +faststart -shortest "{OUT}/AI科普001_横屏16比9_数字人版.mp4" -loglevel error')
    print(sh(f'"{FP}" -v error -show_entries stream=width,height,r_frame_rate -of csv=p=0 "{OUT}/AI科普001_横屏16比9_数字人版.mp4"'))


if __name__ == "__main__":
    main()

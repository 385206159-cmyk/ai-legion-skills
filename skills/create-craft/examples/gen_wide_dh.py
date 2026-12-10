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
os.makedirs(WORK, exist_ok=True)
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
    d = []
    for i, (text, rate, _) in enumerate(LINES):
        await edge_tts.Communicate(text, VOICE, rate=rate).save(f"{WORK}/v{i}.mp3")
        sh(f'"{FF}" -y -i "{WORK}/v{i}.mp3" -ar 48000 -ac 2 "{WORK}/v{i}.wav" -loglevel error')
        d.append(float(sh(f'"{FP}" -v error -show_entries format=duration -of csv=p=0 "{WORK}/v{i}.wav"').strip()))
    return d


def build_audio(durs):
    n = len(durs)
    ins = ["-f lavfi -t 0.45 -i anullsrc=r=48000:cl=stereo"] + [f'-i "{WORK}/v{i}.wav"' for i in range(n)] \
          + [f"-f lavfi -t {GAP} -i anullsrc=r=48000:cl=stereo"] * (n - 1)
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


rng0 = np.random.default_rng(7)
PAPER_ARR = np.zeros((H, W, 3), np.float32)
PAPER_ARR[:, :] = PAPER
PAPER_ARR += rng0.normal(0, 6, (H, W, 1)).astype(np.float32)


def F(p, s):
    return ImageFont.truetype(p, s)


def ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def base_canvas():
    arr = PAPER_ARR.copy()
    g = 72
    for y in range(0, H, g):
        arr[y:y + 1, :, :] -= 9
    for x in range(0, W, g):
        arr[:, x:x + 1, :] -= 9
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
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
        a = ease((prog - i * 0.12) / 0.55)
        if a <= 0:
            continue
        d.text((x, y + i * lh + int((1 - a) * 30)), ln, font=font, fill=fill + (int(255 * a),))
    return y + len(lines) * lh


def hilite_bar(img, x, y, w, h, prog, color=HILITE, alpha=185):
    if prog <= 0:
        return
    ww = int(w * ease(prog))
    if ww <= 2:
        return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([x, y, x + ww, y + h], 8, fill=color + (alpha,))
    img.paste(lay, (0, 0), lay)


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
    if prog <= 0:
        return
    a = ease(prog)
    s = (1.15 - 0.15 * a) * scale
    lay = Image.new("RGBA", (460, 200), (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay)
    dd.rounded_rectangle([6, 6, 454, 194], 12, outline=RED + (235,), width=8)
    f_ = F(F_BOLD, 84)
    bb = dd.textbbox((0, 0), text, font=f_)
    dd.text((230 - (bb[2] - bb[0]) // 2 - bb[0], 100 - (bb[3] - bb[1]) // 2 - bb[1]), text, font=f_, fill=RED + (235,))
    lay = lay.resize((int(460 * s), int(200 * s)), Image.LANCZOS).rotate(ang, expand=True, resample=Image.BICUBIC)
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
    dh_card(img, dh, (p - 0.05) / 0.35)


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
        d.rectangle([RX, y + 6, RX + int(700 * ease((p - 0.55) / 0.4)), y + 68], fill=INK + (255,))
        d.text((RX + 14, y + 14), "需要 40G", font=F(F_BOLD, 30), fill=PAPER + (255,))
        d.rectangle([RX, y + 88, RX + int(420 * ease((p - 0.7) / 0.4)), y + 150], fill=HILITE + (255,))
        d.text((RX + 14, y + 96), "实有 24G", font=F(F_BOLD, 30), fill=INK + (255,))
        d.text((RX + 436, y + 96), "← 差 16G", font=F(F_BOLD, 34), fill=RED + (255,))


def sc_ver(img, d, t, p, dh=None):
    text_block(d, LX, 210, ["第二次，"], F(F_BOLD, 92), INK, 1.14, p)
    text_block(d, LX, 210 + 112, ["驱动版本不对"], F(F_BOLD, 92), INK, 1.14, p - 0.08)
    text_block(d, LX, 470, ["版本对不上，", "加载直接退出。"], F(F_REG, 38), INK2, 1.45, p - 0.4)
    if ease((p - 0.15) / 0.5) <= 0:
        return
    x0, y0, x1 = RX, 216, RW
    hh = 330
    d.rectangle([x0, y0, x1, y0 + hh], outline=INK + (255,), width=4, fill=(255, 255, 255, 232))
    d.line([(x0, y0 + 96), (x1, y0 + 96)], fill=INK + (255,), width=4)
    d.line([(x0 + 380, y0), (x0 + 380, y0 + hh)], fill=INK + (255,), width=4)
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
    # 显存条 24G 上限
    by = 560
    d.text((RX, by - 46), "单卡 24G", font=F(F_REG, 26), fill=INK2 + (255,))
    d.rectangle([RX, by, RW, by + 44], outline=INK + (255,), width=3)
    if p > 0.55:
        wpx = int((RW - RX - 6) * min(1.0, val / 24.0) * ease((p - 0.55) / 0.3))
        d.rectangle([RX + 3, by + 3, RX + 3 + wpx, by + 41], fill=(24, 120, 80) + (235,))
    if p > 0.62:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle([RX - 8, by + 74, RX - 8 + int(360 * ease((p - 0.62) / 0.3)), by + 140], 6, fill=RED + (205,))
        img.paste(lay, (0, 0), lay)
        d.text((RX + 14, by + 90), "4-bit 量化后 11G", font=F(F_BOLD, 34), fill=(255, 255, 255, 255))


def sc_ok(img, d, t, p, dh=None):
    if (p - 0.7) / 0.3 <= 0:
        img.paste(Image.new("RGB", (W, H), BLACK), (0, 0))
        d2 = ImageDraw.Draw(img, "RGBA")
        rows = [("$ python run.py --model llama3-8b --load-4bit", (150, 155, 165)),
                ("loading weights ...", (170, 174, 182)),
                (">> it works.   11.2G / 24G", GREEN)]
        for i, (txt, c) in enumerate(rows):
            a = ease((p - i * 0.08) / 0.25)
            if a > 0:
                d2.text((180, 420 + i * 92), txt, font=F(F_MONOR, 38), fill=c + (int(255 * a),))
        return
    text_block(d, LX, 380, ["它跑起来了。"], F(F_BOLD, 150), INK, 1.0, 1.0)
    text_block(d, LX, 600, ["卡了三天的第一句话"], F(F_REG, 44), INK2, 1.0, 1.0)
    a = ease((p - 0.76) / 0.25)
    if a > 0:
        d.line([(LX, 790), (LX + 64, 856)], fill=(20, 150, 70, int(255 * a)), width=14)
        d.line([(LX + 64, 856), (LX + 200, 694)], fill=(20, 150, 70, int(255 * a)), width=14)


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
    dh_card(img, dh, (p - 0.05) / 0.35)


SCENES = {"hook": sc_hook, "oom": sc_oom, "ver": sc_ver, "quant": sc_quant, "ok": sc_ok, "end": sc_end}


def extract_frames(mp4, n):
    """把数字人片段解码成 n 帧 768x768"""
    if not mp4 or not os.path.exists(mp4):
        return None
    raw = subprocess.run([FF, "-v", "error", "-i", mp4, "-vf", "scale=768:768", "-pix_fmt", "rgb24",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    fs = len(raw) // (768 * 768 * 3)
    out = []
    for i in range(n):
        k = min(fs - 1, int(i * fs / max(1, n)))
        buf = raw[k * 768 * 768 * 3:(k + 1) * 768 * 768 * 3]
        out.append(Image.frombytes("RGB", (768, 768), buf))
    return out


def main():
    hook_mp4 = sys.argv[1] if len(sys.argv) > 1 else ""
    end_mp4 = sys.argv[2] if len(sys.argv) > 2 else ""
    print("· 配音")
    durs = asyncio.run(tts())
    total_a = build_audio(durs)
    tl, cur = [], 0.45
    for dd in durs:
        tl.append((cur, cur + dd)); cur += dd + GAP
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
            fi = min(len(hook_frames) - 1, int((t - tl[seg][0]) * FPS))
            dh = hook_frames[fi]
        elif mode == "end" and end_frames:
            fi = min(len(end_frames) - 1, int((t - tl[seg][0]) * FPS))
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

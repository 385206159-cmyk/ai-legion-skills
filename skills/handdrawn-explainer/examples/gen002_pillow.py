# -*- coding: utf-8 -*-
"""科普 002《先看模型，再算显存》· 横屏 16:9 数字人 + 手册风
复用 001 的引擎（gen6_dh 的纸面/卡片/纸带/终端/红章原语），重写 7 场内容。
用法：python gen002.py [hook.mp4] [end.mp4]
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ENG = r"C:\Users\李宜晋\Doubao\chats\2026-11-25\new-chat-19\科普001_手册风"
sys.path.insert(0, ENG)

import gen6_dh as g   # 只借用绘图层，不触发它的 main
import sfxlib
import fxkit

W, H = g.W, g.H
OUT = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(OUT, "work")
WORK2 = os.path.join(OUT, "work2")
os.makedirs(WORK, exist_ok=True)
os.makedirs(WORK2, exist_ok=True)

FPS = 60
SRC_FPS = 24
REPO = r"F:\cc\products\ai-legion-skills\skills\create-craft\assets\科普001-横屏数字人"

INK, INK2 = g.INK, g.INK2
HILITE, RED, BLUE, GREEN = g.HILITE, g.RED, g.BLUE, (20, 150, 70)
F_BOLD, F_REG, F_MONO, F_MONOR = g.F_BOLD, g.F_REG, g.F_MONO, g.F_MONOR
M, LX, RX = g.M, g.LX, g.RX
F = g.F

CAPTIONS = [
    "上期我说，先算显存，再谈模型。这句话，我说反了。",
    "顺序应该是：先选模型，再算显存。",
    "因为显存够不够，是模型决定的，不是反过来的。",
    "先看参数量。十四 B 的模型，压到四位量化，一个参数半个字节，光权重就七个 G。",
    "同样十四 B，跑八位，权重直接翻到十四 G。",
    "所以第一件事，是把参数和位宽定死，别一边装一边改。",
    "第二块，是上下文。上下文的 KV 缓存，八 k 涨到三十二 k，显存能翻三倍。",
    "做对话的，这一项经常比权重还狠。",
    "第三块，是框架开销。推理框架、CUDA 上下文、显存碎片，固定要留两到三个 G。",
    "所以公式只有一行：显存，等于权重，加缓存，加开销，末尾再多留一成。",
    "算三个实数：七 B 四位，六个 G 能跑；十四 B 四位，十一 G 起步；三十二 B 四位，没有二十四 G 别碰。",
    "先定模型，再算显存，最后才看卡。",
    "反过来的，都在反复重装。",
    "下一期，拆怎么让它真干活。",
]


def base_canvas():
    canvas = g._DESK.copy()
    canvas.alpha_composite(g._PAGE_SHADOW)
    canvas.alpha_composite(g._PAGE)
    canvas.alpha_composite(g._GRID)
    img = canvas.convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    d.line([(M, 100), (W - M, 100)], fill=INK + (215,), width=3)
    d.text((M, 52), "AI 本地部署实录", font=F(F_BOLD, 30), fill=INK + (255,))
    d.text((M + 296, 56), "NO.002", font=F(F_MONO, 26), fill=INK2 + (255,))
    d.text((W - M - 168, 56), "2026.12.11", font=F(F_MONO, 24), fill=INK2 + (255,))
    d.line([(M, 986), (W - M, 986)], fill=INK2 + (90,), width=2)
    d.text((M, 996), "本地部署实录 / 先看模型，再算显存", font=F(F_REG, 22), fill=INK2 + (220,))
    d.text((W - M - 60, 994), "02", font=F(F_MONO, 24), fill=INK2 + (220,))
    return img


def fade_text(img, xy, text, font, fill, a):
    if a <= 0:
        return
    d = ImageDraw.Draw(img, "RGBA")
    d.text(xy, text, font=font, fill=fill + (int(255 * min(1, a)),))


def label(img, x, y, text, size=26, col=INK2, a=1.0):
    fade_text(img, (x, y), text, F(F_BOLD, size), col, a)


def rule(img, x, y, w, prog, col=(i for i in [1])):
    return


def hline(img, x, y, w, prog, col=INK2, width=2):
    a = g.ease_fill(prog)
    if a <= 0:
        return
    d = ImageDraw.Draw(img, "RGBA")
    d.line([(x, y), (x + w * a, y)], fill=col + (150,), width=width)


CARD_A = 1.0        # 人物小卡透明度（片段播完后淡出，避免定格脸）


# ---------------- S0 hook ----------------
def sc_hook(img, t, p, dh=None):
    d = ImageDraw.Draw(img, "RGBA")
    g.dh_card(img, dh, ((p - 0.02) / 0.18) * CARD_A, "口播 · 第 002 期")

    # 旧结论：先算显存 → 再谈模型（被打掉）
    fade_text(img, (RX, 180), "原来说的", F(F_REG, 30), INK2, g.ease((p - 0.05) / 0.2))
    y = 226
    fade_text(img, (RX, y), "先算显存  →  再谈模型", F(F_BOLD, 62), INK2, g.ease((p - 0.08) / 0.25))
    st = g.ease_fill((p - 0.26) / 0.18)
    if st > 0:
        d.line([(RX, y + 44), (RX + 720 * st, y + 26)], fill=RED + (235,), width=9)

    # 改口
    fade_text(img, (RX, y + 120), "这句话，我说反了。", F(F_BOLD, 44), RED, g.ease((p - 0.40) / 0.20))

    # 新结论
    if p > 0.56:
        q = (p - 0.56) / 0.3
        g.hilite_bar(img, RX - 14, 470, 660, 96, q)
        fade_text(img, (RX + 8, 466), "先选模型，再算显存", F(F_BOLD, 76), INK, g.ease(q))
        fade_text(img, (RX + 6, 584), "显存是结果，不是前提", F(F_REG, 34), INK2, g.ease((p - 0.78) / 0.2))

    # 页边旁注
    fade_text(img, (RX + 8, 660), "顺序变了，坑就少一半", F(F_REG, 28), INK2, g.ease((p - 0.86) / 0.14))


# ---------------- S1 权重 ----------------
def sc_weight(img, t, p, dh=None):
    label(img, LX, 168, "① 权重 = 参数 × 位宽", 30, INK2, g.ease(p / 0.2))
    fade_text(img, (LX, 214), "十四 B 的模型，权重能差一倍", F(F_BOLD, 56), INK, g.ease((p - 0.04) / 0.25))

    # 计算说明
    fade_text(img, (LX, 320), "一个参数占几个字节，看位宽：", F(F_REG, 34), INK2, g.ease((p - 0.18) / 0.2))
    fade_text(img, (LX, 376), "4-bit 半个字节        8-bit 一个字节", F(F_REG, 34), INK2, g.ease((p - 0.26) / 0.2))

    base = 560
    # 4-bit 条
    g.strip(img, LX, base, 620, 96, (p - 0.36) / 0.22, (246, 240, 220), "14B × 0.5  =  7 G", F(F_BOLD, 40), INK)
    # 8-bit 条
    g.strip(img, LX, base + 130, 1180, 96, (p - 0.52) / 0.22, (238, 222, 214), "14B × 1     =  14 G", F(F_BOLD, 40), INK)

    fade_text(img, (LX, base + 262), "同样是十四 B，位宽一翻，权重直接翻倍。", F(F_REG, 34), INK2, g.ease((p - 0.74) / 0.2))

    # 右侧注释卡
    if p > 0.60:
        q = g.ease((p - 0.60) / 0.25)
        x0, y0 = 1330, 300
        lay = g._paper_prop(420, 300, base=(252, 246, 226), seed=211)
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * q)))
        g._drop(img, lay, x0, y0, 80, 9)
        fade_text(img, (x0 + 34, y0 + 34), "位宽是开关：", F(F_BOLD, 32), INK, q)
        fade_text(img, (x0 + 34, y0 + 92), "4-bit", F(F_BOLD, 44), INK, q)
        fade_text(img, (x0 + 34, y0 + 152), "→ 能跑", F(F_BOLD, 34), GREEN, q)
        fade_text(img, (x0 + 34, y0 + 214), "8-bit", F(F_BOLD, 44), INK2, q)
        fade_text(img, (x0 + 34, y0 + 268), "→ 大概率爆", F(F_BOLD, 32), RED, q)


# ---------------- S2 KV ----------------
def sc_kv(img, t, p, dh=None):
    label(img, LX, 168, "② KV 缓存 = 上下文长度 × 层数 × 头数", 30, INK2, g.ease(p / 0.2))
    fade_text(img, (LX, 214), "上下文越长，缓存越吃显存", F(F_BOLD, 56), INK, g.ease((p - 0.04) / 0.25))

    x0, base, bw = 190, 830, 250
    bars = [(0.34, 96, "8k", "1×"), (0.52, 210, "16k", "2×"), (0.70, 330, "32k", "3×")]
    for i, (pq, hgt, name, mul) in enumerate(bars):
        q = g.ease_fill((p - pq) / 0.18)
        if q <= 0:
            continue
        x = x0 + i * 330
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([x, base - hgt * q, x + bw, base], fill=(24, 120, 80, 26), outline=(24, 120, 80, 120), width=2)
        filled = int(hgt * q)
        if filled > 6:
            g.hatch(img, (x, base - filled, x + bw, base), 1.0, (24, 120, 80), 10, 3)
        fade_text(img, (x + 8, base + 16), name, F(F_BOLD, 40), INK, q)
        fade_text(img, (x + 120, base + 24), mul, F(F_BOLD, 32), RED if i == 2 else INK2, q)

    d = ImageDraw.Draw(img, "RGBA")
    d.line([(x0 - 20, base), (x0 + 3 * 330 + 40, base)], fill=INK2 + (160,), width=2)

    if p > 0.55:
        q = g.ease((p - 0.55) / 0.25)
        fade_text(img, (1180, 330), "对话类模型", F(F_BOLD, 40), INK, q)
        fade_text(img, (1180, 386), "这一项", F(F_REG, 34), INK2, q)
        fade_text(img, (1180, 434), "经常比权重还狠", F(F_BOLD, 40), RED, q)
        fade_text(img, (1180, 520), "长文档、长记忆", F(F_REG, 28), INK2, q * 0.9)
        fade_text(img, (1180, 560), "就是在这里翻车", F(F_REG, 28), INK2, q * 0.9)


# ---------------- S3 开销 ----------------
def sc_overhead(img, t, p, dh=None):
    label(img, LX, 168, "③ 框架开销", 30, INK2, g.ease(p / 0.2))
    fade_text(img, (LX, 214), "固定要留两到三个 G", F(F_BOLD, 56), INK, g.ease((p - 0.04) / 0.25))

    items = [(0.20, "推理框架", "2–3 G 之外另算", 320), (0.34, "CUDA 上下文", "每个进程一份", 470), (0.48, "显存碎片", "越装越碎", 620)]
    for pq, name, note, yy in items:
        q = g.ease((p - pq) / 0.2)
        if q <= 0:
            continue
        g.draw_check(ImageDraw.Draw(img, "RGBA"), LX + 18, yy + 26, 16, GREEN, 6)
        fade_text(img, (LX + 56, yy), name, F(F_BOLD, 46), INK, q)
        fade_text(img, (LX + 420, yy + 10), note, F(F_REG, 30), INK2, q)

    if p > 0.62:
        q = g.ease((p - 0.62) / 0.25)
        x0, y0 = 1180, 300
        lay = g._paper_prop(480, 260, base=(252, 246, 226), seed=307)
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * q)))
        g._drop(img, lay, x0, y0, 82, 9)
        fade_text(img, (x0 + 36, y0 + 40), "只算权重的人", F(F_REG, 30), INK2, q)
        fade_text(img, (x0 + 36, y0 + 92), "都卡在这一步", F(F_BOLD, 44), INK, q)
        fade_text(img, (x0 + 36, y0 + 170), "权重 7G 不等于 需求 7G", F(F_REG, 30), RED, q)


# ---------------- S4 公式 ----------------
def sc_formula(img, t, p, dh=None):
    label(img, LX, 168, "④ 一行公式", 30, INK2, g.ease(p / 0.2))
    fade_text(img, (LX, 214), "显存 = 权重 + 缓存 + 开销", F(F_BOLD, 64), INK, g.ease((p - 0.03) / 0.2))

    parts = [
        (0.18, "权重", "参数 × 位宽 / 8", (24, 120, 80)),
        (0.34, "缓存", "随上下文线性涨", (60, 96, 200)),
        (0.50, "开销", "框架 + 碎片 2–3G", (150, 110, 40)),
    ]
    for i, (pq, name, note, col) in enumerate(parts):
        q = g.ease((p - pq) / 0.18)
        if q <= 0:
            continue
        x = LX + i * 430
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle([x, 360, x + 390, 560], 14, fill=(255, 255, 255, int(210 * q)),
                            outline=col + (int(170 * q),), width=2)
        fade_text(img, (x + 30, 388), name, F(F_BOLD, 48), col, q)
        fade_text(img, (x + 30, 470), note, F(F_REG, 28), INK2, q)
        if i < 2:
            fade_text(img, (x + 396, 424), "+", F(F_BOLD, 56), INK2, q)

    if p > 0.66:
        q = g.ease((p - 0.66) / 0.22)
        fade_text(img, (LX, 600), "末尾再多留一成 —— 留的是周转，不是浪费。", F(F_BOLD, 40), RED, q)
        fade_text(img, (LX, 668), "按这个数去选卡，才不会被「还差 2G」卡一整晚。", F(F_REG, 32), INK2, q)


# ---------------- S5 算例 ----------------
def sc_case(img, t, p, dh=None):
    label(img, LX, 168, "⑤ 三个实数（4-bit，不含长上下文）", 30, INK2, g.ease(p / 0.2))
    fade_text(img, (LX, 210), "照着对号入座", F(F_BOLD, 52), INK, g.ease((p - 0.03) / 0.22))

    rows = [
        (0.16, "7B", "6 G 能跑", "8 G 卡够用", GREEN),
        (0.34, "14B", "11 G 起步", "12 G 紧张 / 16 G 稳", (150, 110, 40)),
        (0.52, "32B", "24 G 起", "没有 24 G 别碰", RED),
    ]
    y0 = 322
    d = ImageDraw.Draw(img, "RGBA")
    for i, (pq, name, need, note, col) in enumerate(rows):
        q = g.ease((p - pq) / 0.2)
        if q <= 0:
            continue
        y = y0 + i * 172
        d.rounded_rectangle([LX, y, LX + 1500, y + 142], 12,
                            fill=(255, 255, 255, int(200 * q)), outline=col + (int(160 * q),), width=2)
        fade_text(img, (LX + 34, y + 34), name, F(F_BOLD, 62), col, q)
        fade_text(img, (LX + 250, y + 46), need, F(F_BOLD, 44), INK, q)
        fade_text(img, (LX + 700, y + 56), note, F(F_REG, 32), INK2, q)
        # 占用条（按参数量比例，全部落在卡片内）
        full = [110, 220, 330][i]
        wbar = int(full * g.ease_fill((p - pq - 0.05) / 0.22))
        if wbar > 6:
            d.rectangle([LX + 1120, y + 56, LX + 1120 + wbar, y + 94], fill=col + (46,), outline=col + (150,), width=1)

    if p > 0.72:
        q = g.ease((p - 0.72) / 0.22)
        fade_text(img, (LX, 834), "同一个模型，量化方式不同，卡就不是同一张卡。", F(F_REG, 32), INK2, q)


# ---------------- S6 收口 ----------------
def sc_end(img, t, p, dh=None):
    g.dh_card(img, dh, ((p - 0.02) / 0.18) * CARD_A, "口播 · 第 002 期")
    fade_text(img, (RX, 190), "最后一句", F(F_REG, 30), INK2, g.ease((p - 0.05) / 0.2))
    rows = [(0.08, "先定模型", INK), (0.22, "再算显存", INK), (0.38, "最后才看卡", INK)]
    for i, (pq, txt, col) in enumerate(rows):
        q = g.ease((p - pq) / 0.2)
        if q <= 0:
            continue
        y = 246 + i * 116
        g.draw_check(ImageDraw.Draw(img, "RGBA"), RX + 22, y + 36, 20, GREEN, 7)
        fade_text(img, (RX + 70, y), txt, F(F_BOLD, 70), col, q)

    if p > 0.52:
        q = g.ease((p - 0.52) / 0.2)
        fade_text(img, (RX + 6, 640), "反过来的，都在反复重装。", F(F_BOLD, 40), RED, q)

    if p > 0.78:
        q = g.ease((p - 0.78) / 0.18)
        x0, y0 = RX - 4, 730
        lay = g._paper_prop(600, 120, base=(252, 246, 226), seed=409)
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * q)))
        g._drop(img, lay, x0, y0, 88, 10)
        fade_text(img, (x0 + 30, y0 + 34), "下一期：怎么让它真干活", F(F_BOLD, 40), INK, q)


SCENES = [sc_hook, sc_weight, sc_kv, sc_overhead, sc_formula, sc_case, sc_end]
DH_MODES = ["hook", None, None, None, None, None, "end"]


def wrap(text, font, maxw):
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    out, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=font) > maxw and cur:
            out.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def main():
    global CARD_A
    hook_mp4 = sys.argv[1] if len(sys.argv) > 1 else ""
    end_mp4 = sys.argv[2] if len(sys.argv) > 2 else ""
    sj = json.load(open(os.path.join(WORK, "st.json"), encoding="utf-8"))
    onsets = sj["onsets"]
    total = sj["total"]
    if len(sys.argv) > 3:
        total = float(sys.argv[3])
        print("· 试渲染到", total, "s")

    bounds = [onsets[0], onsets[3], onsets[6], onsets[8], onsets[9], onsets[10], onsets[11], total]
    tl = list(zip(bounds[:-1], bounds[1:]))
    durs = [e - s for s, e in tl]
    print("· 场次", [(round(a, 2), round(b, 2)) for a, b in tl])

    hook_frames = g.extract_frames(hook_mp4, 90) if hook_mp4 else []
    end_frames = g.extract_frames(end_mp4, 90) if end_mp4 else []
    _still_p = os.path.join(WORK2, "dh_in.png")
    STILL = Image.open(_still_p).convert("RGB") if os.path.exists(_still_p) else None

    # 口型滞后补偿：xcorr 测出 mouth[i]≈audio[i+N]，合成时视频帧索引减 N（画面后置）
    try:
        _lag = json.load(open(os.path.join(WORK2, "lag.json"), encoding="utf-8"))
    except Exception:
        _lag = {}
    LAG = {"hook": int(_lag.get("hook", 0)), "end": int(_lag.get("end", 0))}
    print("· 口型补偿(帧)", LAG)

    ev = []
    for k, (s, e) in enumerate(tl):
        d = e - s
        q = lambda x, s=s, d=d: s + x * d * 0.62
        if k == 0:
            ev += [(s, "hit", 0.9, 0.0), (q(0.26), "pen", 0.8, 0.2), (q(0.56), "whoosh", 0.6, -0.1),
                   (q(0.60), "squeak", 0.8, 0.1)]
        elif k == 1:
            ev += [(q(0.36), "slide", 0.8, -0.2), (q(0.52), "slide", 0.75, 0.1), (q(0.74), "tick", 0.45)]
        elif k == 2:
            ev += [(q(0.34), "tick", 0.6, -0.2), (q(0.52), "tick", 0.6, 0.0), (q(0.70), "tick", 0.6, 0.2),
                   (q(0.56), "buzz", 0.35, 0.1)]
        elif k == 3:
            ev += [(q(0.20), "tick", 0.5, -0.2), (q(0.34), "tick", 0.5, 0.0), (q(0.48), "tick", 0.5, 0.2)]
        elif k == 4:
            ev += [(q(0.18), "roll", 0.7), (q(0.34), "roll", 0.6), (q(0.50), "roll", 0.6), (q(0.66), "pen", 0.7)]
        elif k == 5:
            ev += [(q(0.16), "slide", 0.7), (q(0.34), "slide", 0.7), (q(0.52), "slide", 0.7)]
        else:
            ev += [(q(0.08), "tick", 0.5), (q(0.22), "tick", 0.5), (q(0.38), "tick", 0.5),
                   (q(0.52), "pen", 0.8), (q(0.80), "slide", 0.75, 0.2)]

    # 事件表统一成 4 元组 (t, name, gain, pan)，sfxlib 只吃 4 元组
    ev = [(e[0], e[1], e[2], (e[3] if len(e) > 3 else 0.0)) for e in ev]
    sfx = sfxlib.render_events(ev, total)
    g.sh(f'"{g.FF}" -y -i "{WORK}/voice.wav" -af '
         f'"highpass=f=92,equalizer=f=285:t=q:w=1.2:g=-2.2,equalizer=f=3000:t=q:w=1.4:g=1.8,'
         f'equalizer=f=7800:t=q:w=1.6:g=-3.5,acompressor=threshold=-18dB:ratio=2.6:attack=6:release=170,'
         f'aecho=0.82:0.58:13|31|57:0.10|0.055|0.026,alimiter=limit=0.95" '
         f'-ar 48000 -ac 2 "{WORK}/voice_proc.wav" -loglevel error')

    import wave
    pcm = (np.clip(sfx, -1, 1) * 32767).astype(np.int16)
    with wave.open(f"{WORK}/sfx.wav", "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sfxlib.SR)
        w.writeframes(pcm.tobytes())

    n = int(total * FPS)
    fdir = os.path.join(WORK, "frames")
    os.makedirs(fdir, exist_ok=True)
    for f in os.listdir(fdir):
        os.remove(os.path.join(fdir, f))

    fcap = F(F_BOLD, 42)
    rng = np.random.default_rng(5)
    grain = rng.normal(0, 1.4, (H, W, 1)).astype(np.float32)

    for i in range(n):
        t = i / FPS
        seg = 0
        for k, (s, e) in enumerate(tl):
            if t >= s:
                seg = k
        s, e = tl[seg]
        # 字幕索引先算出来，画面进度跟着「当前句子」走，避免一句画面停 10 秒
        si = 0
        for k, o in enumerate(onsets):
            if t >= o:
                si = k
        IDX = [0, 3, 6, 8, 9, 10, 11, len(onsets)]
        c0 = IDX[seg]
        c1 = min(IDX[seg + 1], len(CAPTIONS))
        ncap = max(1, c1 - c0)
        t_next = onsets[si + 1] if si + 1 < len(onsets) else total
        frac = (t - onsets[si]) / max(0.4, t_next - onsets[si])
        frac_eff = min(1.0, frac * 2.2)  # 句内前 45% 就把该句的元素出齐，别等到句尾才动
        p = min(1.0, max(0.0, (min(si, c1 - 1) - c0 + frac_eff) / ncap))
        if seg == 0 or seg == len(tl) - 1:
            # 首尾两场是钩子/收尾，元素必须早出齐，不能跟着长句慢慢来
            p = min(1.0, max(0.0, (t - s) / max(0.5, durs[seg] * 0.34)))
        img = base_canvas()
        dh = None
        mode = DH_MODES[seg]
        if mode in ("hook", "end"):
            el = t - s
            if el >= 4.4 and STILL is not None:
                CARD_A = 1.0
            else:
                CARD_A = 1.0 if el < 4.0 else max(0.0, (4.4 - el) / 0.4)
        else:
            CARD_A = 1.0
        if mode == "hook" and hook_frames:
            fi = int((t - s) * SRC_FPS) - LAG["hook"]
            fi = max(0, min(fi, 52))
            dh = hook_frames[max(0, min(len(hook_frames) - 1, fi))]
        elif mode == "end" and end_frames:
            fi = int((t - s) * SRC_FPS) - LAG["end"]
            fi = max(0, min(fi, 80))
            dh = end_frames[max(0, min(len(end_frames) - 1, fi))]
        if mode in ("hook", "end") and (t - s) >= 4.4 and STILL is not None:
            dh = STILL
        SCENES[seg](img, t, p, dh)

        # 字幕：按当前句
        si = 0
        for k, o in enumerate(onsets):
            if t >= o:
                si = k
        cap = CAPTIONS[si].rstrip("。")
        # 字幕永远压成一行：字号自适应缩，避免两行时框变高压住正文
        fs = 42
        while fs > 26 and F(F_BOLD, fs).getlength(cap) > 1540:
            fs -= 2
        fcap = F(F_BOLD, fs)
        lines = [cap]
        d = ImageDraw.Draw(img, "RGBA")
        box_h = 40 + len(lines) * 56
        d.rounded_rectangle([180, 938 - box_h + 40, W - 180, 938 + 40], 10, fill=(24, 24, 26, 232),
                            outline=(250, 250, 248, 40), width=1)
        for j, ln in enumerate(lines):
            tw = d.textlength(ln, font=fcap)
            d.text(((W - tw) / 2, 950 - box_h + 40 + j * 56), ln, font=fcap, fill=(255, 255, 255, 255))
        # 句内进度细线：保证任何时刻画面都有微小变化
        lw = int(1520 * min(1.0, frac))
        if lw > 4:
            d.line([(200, 970), (200 + lw, 970)], fill=(255, 255, 255, 120), width=3)

        a = np.asarray(img).astype(np.float32) + grain
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        img.convert("RGB").save(os.path.join(fdir, f"f{i:05d}.png"), compress_level=1)
        if i % 300 == 0:
            print("  frame", i, "/", n)

    print("· 编码")
    g.sh(f'"{g.FF}" -y -framerate {FPS} -i "{fdir}/f%05d.png" -c:v libx264 -preset medium -crf 18 '
         f'-pix_fmt yuv420p -r {FPS} "{WORK}/pic.mp4" -loglevel error')
    g.sh(f'"{g.FF}" -y -i "{WORK}/pic.mp4" -i "{WORK}/voice_proc.wav" -i "{WORK}/sfx.wav" '
         f'-filter_complex "[1:a]volume=1.0[v];[2:a]volume=0.72[s];[v][s]amix=inputs=2:duration=first:dropout_transition=0,'
         f'loudnorm=I=-14:TP=-1.5:LRA=9[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k '
         f'-movflags +faststart "{OUT}/AI科普002_横屏16比9_数字人版.mp4" -loglevel error')
    print(g.sh(f'"{g.FP}" -v error -show_entries stream=width,height,r_frame_rate -show_entries format=duration '
               f'-of csv=p=0 "{OUT}/AI科普002_横屏16比9_数字人版.mp4"'))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""演示型科普片的排版引擎（皮肤库 + 段函数参考实现）。

皮肤：深底监控/终端风（#090B0E→#11151B 渐变 + 80px 网格 + 左上青晕），
等宽 consola 跑数字与命令，中文必须用 msyh / msyhbd（用等宽中文字体会出方块）。

段函数（复制后按本期文案改，不要抽象成配置——改代码比配参数快）：
  seg_fail  终端 + 红条报错 + 右侧显存仪
  seg_probe 真数据曲线 + PEAK NOW
  seg_calc  三行算式 + 容量条分解
  seg_vs    左错右对两栏
  seg_person 真人全画幅 + 右侧关键词（四边羽化，不留硬直角）

用法：
  set EP_DIR=<项目目录>
  python render_skin.py preview      # 只出几张静帧看版式
"""
import csv
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.environ.get("EP_DIR", os.getcwd())
WORK = os.path.join(ROOT, "work")
V2 = os.path.join(WORK, "v2")
W, H, FPS = 1920, 1080, 30
FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"

FB = r"C:\Windows\Fonts\msyhbd.ttc"
FR = r"C:\Windows\Fonts\msyh.ttc"
FM = r"C:\Windows\Fonts\consola.ttf"

BG0, BG1 = (9, 11, 14), (17, 21, 27)
PANEL = (20, 25, 32)
EDGE = (40, 48, 58)
TXT = (232, 230, 224)
DIM = (138, 147, 158)
CYAN = (53, 208, 192)
AMBER = (242, 181, 68)
RED = (229, 83, 61)
GREEN = (70, 196, 121)


def F(path, size):
    return ImageFont.truetype(path, size)


def bg_canvas():
    """皮肤入口：由环境变量 EP_SKIN 选套（terminal/blueprint/dashboard/code/film/studio/lab/nightmap）。
    换套时同步把强调色 CYAN 换成该皮肤的 accent，段函数即可复用。
    """
    try:
        import skins
    except ImportError:
        skins = None
    if skins is not None:
        im, accent = skins.get(os.environ.get("EP_SKIN", "terminal"))()
        if BRAND.get("accent"):
            accent = tuple(BRAND["accent"])
        globals()["CYAN"] = accent
        return im
    # 兜底：无 skins.py 时用内置 terminal 皮肤
    a = np.zeros((H, W, 3), np.float32)
    for y in range(H):
        t = y / H
        a[y, :] = np.array(BG0) * (1 - t) + np.array(BG1) * t
    im = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill=(255, 255, 255, 5))
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 5))
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    gd.ellipse([-400, -500, 900, 500], fill=(53, 208, 192, 16))
    gl = gl.filter(ImageFilter.GaussianBlur(160))
    im = Image.alpha_composite(im.convert("RGBA"), gl)
    return im.convert("RGB")


def load_brand():
    """品牌包随模板走：<EP_DIR>/brand.json。缺省用佑心宁容的默认值。
    字段：short（顶栏字） / name（品牌名，片内只露这个） / accent（[r,g,b] 覆盖皮肤强调色）
    """
    p = os.path.join(ROOT, "brand.json")
    default = {"short": "YXN / LOCAL-LLM", "name": "佑心宁容", "accent": None}
    if not os.path.exists(p):
        return default
    try:
        import json
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        default.update({k: v for k, v in d.items() if v is not None})
    except Exception:
        pass
    return default


BRAND = load_brand()


def topbar(d, tag, tcode):
    d.rectangle([0, 0, W, 46], fill=(8, 10, 13, 235))
    d.line([(0, 46), (W, 46)], fill=(34, 41, 50, 255), width=1)
    fb = F(FM, 21)
    head = BRAND.get("short", "YXN / LOCAL-LLM")
    d.text((40, 11), head, font=fb, fill=DIM)
    hx = 40 + d.textlength(head, font=fb) + 18
    d.ellipse([hx, 17, hx + 10, 27], fill=CYAN)
    d.text((hx + 22, 11), tag, font=F(FR, 20), fill=(198, 205, 213))
    d.text((W - 190, 11), tcode, font=F(FM, 21), fill=DIM)


def caption(im, text, sub=None):
    d = ImageDraw.Draw(im, "RGBA")
    f = F(FB, 46)
    tw = d.textlength(text, font=f)
    maxw = 1680
    if tw > maxw:
        f = F(FB, int(46 * maxw / tw))
        tw = d.textlength(text, font=f)
    padx, h = 34, 74
    x0 = (W - tw) / 2 - padx
    y0 = H - 118
    d.rounded_rectangle([x0, y0, x0 + tw + padx * 2, y0 + h], 12, fill=(6, 8, 11, 214))
    d.text(((W - tw) / 2, y0 + 12), text, font=f, fill=(246, 244, 238))
    if sub:
        d.text((W - 60, y0 + h + 8), sub, font=F(FM, 20), fill=DIM, anchor="ra")


def panel(d, box, r=14, fill=PANEL, edge=EDGE):
    d.rounded_rectangle(box, r, fill=fill, outline=edge, width=2)


def load_probe():
    """读真数据 work/vram_probe.csv；没有就造一条形状真实的占位曲线（仅用于 preview 看版式，
    成片绝对不能用占位数据——真数据必须来自 probe_vram.py 的实测）。"""
    p = os.path.join(WORK, "vram_probe.csv")
    if not os.path.exists(p):
        print("WARN 没有 vram_probe.csv，用占位曲线（仅供版式预览）", flush=True)
        n = 53
        t = np.linspace(0, 20, n)
        v = np.concatenate([np.full(6, 8800), np.linspace(8800, 15770, 8),
                            np.full(n - 14, 15770)]).astype(int)
        return t, v
    ts, vs = [], []
    with open(p, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ts.append(float(r["t"]))
            vs.append(int(r["vram_mib"]))
    return np.array(ts), np.array(vs)


T, V = load_probe()


def curve_at(frac):
    """frac 0..1 取到曲线第几个点"""
    n = max(2, int(len(V) * frac))
    return V[:n]


def fmt_g(mib):
    return "%.1f" % (mib / 1024.0)


# ---------------- seg: fail ----------------
def seg_fail(t, dur):
    im = bg_canvas()
    d = ImageDraw.Draw(im, "RGBA")
    topbar(d, "错误示范 / 先装后算", "01:%04.1f" % t)

    # 终端窗
    panel(d, [80, 110, 1180, 860], 16)
    d.rectangle([80, 110, 1180, 168], fill=(27, 33, 41, 255))
    d.rounded_rectangle([80, 110, 1180, 860], 16, outline=EDGE, width=2)
    for i, c in enumerate([RED, AMBER, GREEN]):
        d.ellipse([104 + i * 28, 128, 118 + i * 28, 142], fill=c)
    d.text((196, 124), "bash — local", font=F(FM, 20), fill=DIM)

    lines = [
        ("$ ollama run qwen2.5:14b", TXT, 0.3),
        ("pulling manifest .......... done", DIM, 1.1),
        ("loading weights  14.8 GB", TXT, 2.1),
        ("allocating kv cache", TXT, 3.2),
        ("warming up cuda kernels", TXT, 4.1),
    ]
    y = 200
    for txt, col, t0 in lines:
        if t >= t0:
            vis = min(1.0, (t - t0) / 0.5)
            n = max(1, int(len(txt) * vis))
            d.text((120, y), txt[:n], font=F(FM, 28), fill=col)
            if vis >= 1.0 and "loading" in txt:
                d.text((900, y), "█", font=F(FM, 26), fill=AMBER)
        y += 58

    # OOM 红条
    if t >= 4.9:
        k = min(1.0, (t - 4.9) / 0.35)
        hgt = int(120 * k)
        d.rounded_rectangle([120, 620, 1140, 620 + hgt], 10, fill=(52, 16, 14, 235),
                            outline=(200, 62, 48, 255), width=2)
        if k > 0.6:
            d.text((150, 636), "CUDA out of memory", font=F(FB, 44), fill=(255, 120, 100))
            d.text((150, 692), "GPU has 16376 MiB total, 412 MiB free", font=F(FM, 24), fill=(235, 170, 160))
        if int(t * 6) % 2 == 0:
            d.rectangle([80, 110, 1180, 860], outline=(229, 83, 61, 130), width=4)

    # 右侧显存仪
    panel(d, [1240, 110, 1840, 860], 16)
    d.text((1276, 138), "GPU MEMORY", font=F(FM, 22), fill=DIM)
    frac = min(1.0, max(0.0, (t - 1.0) / 4.6))
    seg = curve_at(frac) if frac > 0 else V[:1]
    used = seg[-1]
    total = 16376

    bx, by, bw, bh = 1276, 200, 120, 560
    d.rounded_rectangle([bx, by, bx + bw, by + bh], 8, fill=(12, 15, 19), outline=EDGE, width=2)
    fh = int(bh * used / total)
    col = RED if used / total > 0.93 else (AMBER if used / total > 0.8 else CYAN)
    d.rounded_rectangle([bx, by + bh - fh, bx + bw, by + bh], 8, fill=col + (235,))
    d.line([(bx - 10, by + bh * (1 - 0.93)), (bx + bw + 10, by + bh * (1 - 0.93))],
           fill=(255, 90, 70, 200), width=3)
    d.text((bx + bw + 14, by + bh * (1 - 0.93) - 26), "警戒", font=F(FM, 18), fill=(255, 110, 90, 190))
    d.text((bx + bw + 14, by + bh * (1 - 0.93) - 2), "93%", font=F(FM, 18), fill=(255, 110, 90, 190))

    big = F(FB, 92)
    d.text((1460, 240), fmt_g(used), font=big, fill=col)
    d.text((1460, 348), "/ 16.0 G", font=F(FB, 34), fill=DIM)
    d.text((1460, 470), "GPU UTIL", font=F(FM, 22), fill=DIM)
    util = int(min(99, 20 + 78 * frac)) if frac > 0 else 0
    d.text((1460, 500), "%3d %%" % util, font=F(FM, 52), fill=TXT)
    d.text((1460, 620), "进程状态", font=F(FR, 22), fill=DIM)
    st = "RUNNING" if t < 4.9 else "KILLED"
    d.text((1460, 652), st, font=F(FM, 34), fill=(GREEN if st == "RUNNING" else RED))

    caption(im, "先下模型直接装 —— 显存顶到 97%，进程被杀")
    return im


# ---------------- seg: probe ----------------
def seg_probe(t, dur, title=None, sub=None, cap=None, tag="实测 / 本机真跑", full=False):
    """真数据曲线段。title/sub/cap 可覆盖默认文案；full=True 一开场就画完整曲线
    （结果式脚本第一段必须用 full，观众第一眼看到的是"已经跑完的图"，不是重新爬坡）。"""
    im = bg_canvas()
    d = ImageDraw.Draw(im, "RGBA")
    topbar(d, tag, "02:%04.1f" % t)
    d.text((80, 92), title or "真跑一次，看它到底吃多少", font=F(FB, 54), fill=TXT)
    d.text((80, 162), sub or "RTX 4070 Ti SUPER · 16 GB · 采样间隔 0.4s", font=F(FR, 22), fill=DIM)

    # 图表框
    panel(d, [80, 220, 1840, 800], 16)
    gx0, gy0, gx1, gy1 = 160, 300, 1370, 760
    d.text((110, 240), "MEMORY (MiB)", font=F(FM, 20), fill=DIM)
    for v in (0, 4096, 8192, 12288, 16376):
        y = gy1 - (gy1 - gy0) * v / 16376
        d.line([(gx0, y), (gx1, y)], fill=(255, 255, 255, 14), width=1)
        d.text((110, y - 12), "%5d" % v, font=F(FM, 18), fill=(96, 104, 114))
    # 16G 顶线
    ytop = gy1 - (gy1 - gy0)
    d.line([(gx0, ytop), (gx1, ytop)], fill=(229, 83, 61, 150), width=2)

    frac = min(1.0, t / 1.2) if full else min(1.0, t / max(0.1, dur - 0.5))
    seg = curve_at(frac)
    n = len(seg)
    if n >= 2:
        pts = []
        for i, v in enumerate(seg):
            x = gx0 + (gx1 - gx0) * i / max(1, len(V) - 1)
            y = gy1 - (gy1 - gy0) * v / 16376
            pts.append((x, y))
        d.line(pts, fill=AMBER, width=5, joint="curve")
        # 面积
        poly = pts + [(pts[-1][0], gy1), (pts[0][0], gy1)]
        d.polygon(poly, fill=(242, 181, 68, 26))
        # 定格后不能死图：末点做呼吸脉冲（结果段常定格 4~6s）
        pulse = 1.0 + 0.45 * (0.5 + 0.5 * math.sin(t * 5.0))
        rr = 8 * pulse
        d.ellipse([pts[-1][0] - rr * 2.4, pts[-1][1] - rr * 2.4,
                   pts[-1][0] + rr * 2.4, pts[-1][1] + rr * 2.4],
                  outline=(255, 236, 200, int(70 + 60 * math.sin(t * 5.0))), width=2)
        d.ellipse([pts[-1][0] - rr, pts[-1][1] - rr, pts[-1][0] + rr, pts[-1][1] + rr],
                  fill=(255, 236, 200))
        cur = seg[-1] if not full else max(seg)
    else:
        cur = V[0]

    # 当前读数
    panel(d, [1400, 240, 1800, 420], 12, fill=(12, 16, 21))
    d.text((1428, 258), "PEAK NOW", font=F(FM, 20), fill=DIM)
    d.text((1428, 288), fmt_g(cur), font=F(FB, 74), fill=AMBER)
    d.text((1600, 344), "GB", font=F(FB, 30), fill=DIM)

    peak = int(cur)
    bottom = "峰值 %d MiB / 16376 MiB    剩余 %d MiB" % (peak, 16376 - peak)
    d.text((gx0, gy1 + 18), bottom, font=F(FR, 24), fill=(196, 203, 212))

    caption(im, cap or "真跑一次：峰值 15.4 G，16G 的卡只剩 0.6 G")
    return im


# ---------------- seg: cta_card ----------------
def seg_cta_card(t, dur, title="16G / 24G", sub="都能跑多大", cap=None,
                 tag="收尾 / 对照表", rows=None, cta_word="「显存」"):
    """结尾收束卡：一段小对照表 + 一个具体动作。缓慢推镜避免死图。

    为什么要有这个段：H3 人物素材是按某一版台词生成的，换台词就必然对不上唇，
    且帧率若不是 30fps 还会被快放。台词只要改过，就不要再复用旧人物素材——
    宁可上图形卡，也不要一张嘴型乱动的假脸。
    """
    im = bg_canvas()
    d = ImageDraw.Draw(im, "RGBA")
    topbar(d, tag, "06:%04.1f" % (t + 0.5))

    # 左：标题三行
    d.text((110, 196), "这张对照表", font=F(FR, 30), fill=DIM)
    d.text((110, 248), title, font=F(FB, 88), fill=TXT)
    d.text((110, 360), sub, font=F(FB, 88), fill=TXT)
    d.text((110, 486), "14B 四位量化 · 权重 7G · 上下文 4K", font=F(FR, 25), fill=(140, 150, 162))

    # 左：小表格（3 列 × 4 行）
    rows = rows or [("显存", "14B 四位", "建议"),
                    ("8 G", "跑不动", "上 7B"),
                    ("16 G", "能跑", "余 0.6G"),
                    ("24 G", "能跑", "余 8G")]
    x0, y0, cw, rh = 110, 556, 306, 74
    for r, row in enumerate(rows):
        for c, txt in enumerate(row):
            x, y = x0 + c * cw, y0 + r * rh
            d.rounded_rectangle([x, y, x + cw - 10, y + rh - 10], 8,
                                fill=(28, 36, 48, 230) if r == 0 else (16, 21, 29, 225),
                                outline=(255, 255, 255, 16), width=1)
            if r == 0:
                col, fnt = (128, 138, 150), F(FR, 22)
            elif c == 0:
                col, fnt = TXT, F(FB, 30)
            elif c == 1 and row[1] == "跑不动":
                col, fnt = (232, 96, 78), F(FB, 30)
            elif c == 1:
                col, fnt = AMBER, F(FB, 30)
            else:
                col, fnt = (156, 166, 178), F(FR, 26)
            d.text((x + 20, y + (rh - 10 - 36) // 2), txt, font=fnt, fill=col)

    # 右：CTA 块
    panel(d, [1160, 250, 1810, 700], 16, fill=(12, 16, 21))
    d.text((1200, 292), "评论区回两个字", font=F(FR, 28), fill=(140, 150, 162))
    d.text((1200, 344), cta_word, font=F(FB, 84), fill=AMBER)
    d.line([(1200, 470), (1770, 470)], fill=(255, 255, 255, 22), width=1)
    d.text((1200, 500), "我直接把这张表发你", font=F(FR, 30), fill=TXT)
    d.text((1200, 556), "不是模板，是本机实测的数", font=F(FR, 26), fill=(150, 160, 172))
    d.text((1200, 606), "16G / 24G / 48G 都给范围", font=F(FR, 26), fill=(150, 160, 172))

    caption(im, cap or "对照表整理好了，评论区回「显存」我发你")

    # 缓推 1.0 → 1.035，去掉定格死图（结尾常停 4~5s）
    z = 1.0 + 0.035 * min(1.0, t / max(0.1, dur))
    if z > 1.001:
        w, h = im.size
        nw, nh = int(w / z), int(h / z)
        im = im.crop(((w - nw) // 2, (h - nh) // 2, (w + nw) // 2, (h + nh) // 2)).resize(
            (w, h), Image.LANCZOS)
    return im


# ---------------- seg: calc ----------------
def seg_calc(t, dur):
    im = bg_canvas()
    d = ImageDraw.Draw(im, "RGBA")
    topbar(d, "先算 / 再买", "03:%04.1f" % t)
    d.text((80, 92), "别猜，按数算", font=F(FB, 54), fill=TXT)

    rows = [
        ("01", "14B 模型 × 0.5 B/参数", "= 7.0 G", CYAN, 0.4),
        ("02", "KV 缓存 + 上下文", "≈ 4.8 G", CYAN, 2.4),
        ("03", "合计占用（16G 卡里）", "≈ 11.8 G", AMBER, 4.4),
    ]
    y = 220
    for num, name, val, col, t0 in rows:
        if t >= t0:
            a = min(1.0, (t - t0) / 0.35)
            panel(d, [80, y, 1240, y + 150], 12, fill=(18, 22, 28))
            d.text((110, y + 24), num, font=F(FM, 30), fill=(78, 88, 100))
            d.text((180, y + 30), name, font=F(FB, 40), fill=(210, 216, 224))
            if num == "01":
                d.text((180, y + 92), "四位量化，实测量级", font=F(FR, 20), fill=(96, 104, 114))
            d.text((1160, y + 40), val, font=F(FM, 54), fill=col, anchor="ra")
        y += 180

    # 右侧显卡条：16G 分解
    panel(d, [1300, 220, 1840, 830], 16)
    d.text((1330, 246), "16 G 显卡里怎么分", font=F(FB, 30), fill=TXT)
    bx, by, bw, bh = 1330, 320, 140, 420
    d.rounded_rectangle([bx, by, bx + bw, by + bh], 10, fill=(11, 14, 18), outline=EDGE, width=2)
    w7 = int(bh * 7.0 / 16)
    w48 = int(bh * 4.8 / 16)
    if t >= 0.6:
        d.rectangle([bx, by + bh - w7, bx + bw, by + bh], fill=CYAN + (230,))
        d.text((bx + bw + 16, by + bh - w7 - 6), "权重 7.0G", font=F(FB, 26), fill=CYAN)
    if t >= 2.6:
        d.rectangle([bx, by + bh - w7 - w48, bx + bw, by + bh - w7], fill=(53, 160, 208, 230))
        d.text((bx + bw + 16, by + bh - w7 - w48 - 6), "缓存 4.8G", font=F(FB, 26), fill=(90, 180, 225))
    if t >= 4.6:
        d.text((1810, 248), "合计 11.8G", font=F(FB, 30), fill=AMBER, anchor="ra")
        d.text((bx + bw + 16, by + 6), "余量 4.2G", font=F(FM, 24), fill=(120, 130, 142))

    caption(im, "14B 四位 = 7G 权重 + 缓存 ≈ 11.8G，11G 是起步")
    return im


# ---------------- seg: vs ----------------
def seg_vs(t, dur):
    im = bg_canvas()
    d = ImageDraw.Draw(im, "RGBA")
    topbar(d, "两种顺序 / 两种结果", "04:%04.1f" % t)

    # 左右两栏
    d.rectangle([0, 46, W // 2 - 2, H], fill=(24, 12, 12, 90))
    d.rectangle([W // 2 + 2, 46, W, H], fill=(10, 24, 18, 90))
    d.line([(W // 2, 46), (W // 2, H)], fill=(60, 68, 78), width=2)

    d.text((96, 96), "错", font=F(FB, 76), fill=RED)
    d.text((180, 128), "先装，后算", font=F(FB, 40), fill=(232, 178, 170))
    d.text((W // 2 + 96, 96), "对", font=F(FB, 76), fill=GREEN)
    d.text((W // 2 + 180, 128), "先算，后装", font=F(FB, 40), fill=(176, 226, 196))

    left = ["下载 14.8G 权重", "直接加载到显存", "CUDA out of memory", "清理、重下、再试"]
    right = ["算权重：7.0G", "加缓存：11.8G", "按 11G 选位宽/卡", "一次跑通，不再重装"]
    step = (dur - 1.6) / 4.0
    for col_x, items, col, mark in ((96, left, RED, "x"), (W // 2 + 96, right, GREEN, "v")):
        y = 260
        for i, s in enumerate(items):
            t0 = 0.5 + i * step
            if t >= t0:
                a = min(1.0, (t - t0) / 0.3)
                box = [col_x, y, col_x + 700, y + 108]
                d.rounded_rectangle(box, 10, fill=(col[0], col[1], col[2], int(28 * a)),
                                    outline=(col[0], col[1], col[2], int(170 * a)), width=2)
                if mark == "x":
                    d.line([(col_x + 34, y + 34), (col_x + 70, y + 70)], fill=col + (int(240 * a),), width=6)
                    d.line([(col_x + 70, y + 34), (col_x + 34, y + 70)], fill=col + (int(240 * a),), width=6)
                else:
                    d.line([(col_x + 34, y + 56), (col_x + 52, y + 76)], fill=col + (int(240 * a),), width=6)
                    d.line([(col_x + 52, y + 76), (col_x + 86, y + 30)], fill=col + (int(240 * a),), width=6)
                d.text((col_x + 96, y + 30), s, font=F(FB, 34), fill=(232, 236, 240, int(245 * a)))
                if i == 2 and col is RED and t >= t0 + 0.6:
                    d.line([(col_x + 96, y + 54), (col_x + 96 + d.textlength(s, font=F(FB, 34)), y + 54)],
                           fill=(229, 83, 61, 220), width=3)
            y += 150

    if t > dur - 1.4:
        k = min(1.0, (t - (dur - 1.4)) / 0.4)
        f = F(FB, 56)
        txt = "顺序对了，装机才不用重来"
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 40, 880, (W + tw) / 2 + 40, 986], 12,
                            fill=(8, 10, 13, int(210 * k)))
        d.text(((W - tw) / 2, 898), txt, font=f, fill=(246, 232, 200, int(255 * k)))
    return im


# ---------------- 真人段底板 ----------------
def person_bg():
    im = bg_canvas()
    return im


_PMASK = {}


def _person_mask(size):
    if size in _PMASK:
        return _PMASK[size]
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    WL, WR, WT, WB = 90, 90, 70, 160
    v = np.full((size, size), 255.0, np.float32)
    v = np.minimum(v, np.clip(xx / WL, 0, 1) * 255)
    v = np.minimum(v, np.clip((size - 1 - xx) / WR, 0, 1) * 255)
    v = np.minimum(v, np.clip(yy / WT, 0, 1) * 255)
    v = np.minimum(v, np.clip((size - 1 - yy) / WB, 0, 1) * 255)
    m = Image.fromarray(v.astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(9))
    _PMASK[size] = m
    return m


def paste_person(im, path, x=110, size=1000):
    p = Image.open(path).convert("RGB").resize((size, size), Image.LANCZOS)
    # 四边羽化：左右 90px、顶部 70px、底部 160px，融进底色不留硬直角
    im.paste(p, (x, (H - size) // 2), _person_mask(size))
    return im


def seg_person(t, dur, img, title, keys, tag, cap, ch="00"):
    im = person_bg()
    paste_person(im, img)
    d = ImageDraw.Draw(im, "RGBA")
    topbar(d, tag, "%s:%04.1f" % (ch, t))
    x = 1240
    d.text((x, 210), title, font=F(FB, 58), fill=TXT)
    d.line([(x, 300), (x + 96, 300)], fill=AMBER, width=5)
    y = 360
    for i, k in enumerate(keys):
        t0 = 0.35 + i * 0.45
        if t >= t0:
            a = min(1.0, (t - t0) / 0.3)
            d.text((x, y), k, font=F(FB, 46), fill=(232, 230, 224, int(250 * a)))
            d.text((x, y + 62), "· · · · · · · · ·", font=F(FM, 18), fill=(90, 100, 112, int(150 * a)))
        y += 132
    caption(im, cap)
    return im


def seg_plate(t, dur, path, title, keys, tag, ch="00", cap=None, side="left"):
    """素材铺底段：素材库的图铺满画面（压暗 45%），标题与要点压在上面。
    用途：场景/氛围/环境交代、人物不在场的过渡；**不得用来冒充实测画面**。"""
    im = Image.open(path).convert("RGB")
    # cover 缩放
    r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r + 0.5), int(im.height * r + 0.5)), Image.LANCZOS)
    x0 = (im.width - W) // 2
    y0 = (im.height - H) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H))
    # 压暗 + 侧边渐变，保证文字可读
    im = ImageEnhance.Brightness(im).enhance(0.45)
    veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veil)
    if side == "left":
        for i in range(int(W * 0.62)):
            vd.line([(i, 0), (i, H)], fill=(6, 8, 11, int(190 * (1 - i / (W * 0.62)))))
    else:
        for i in range(int(W * 0.62)):
            xx = W - i
            vd.line([(xx, 0), (xx, H)], fill=(6, 8, 11, int(190 * (1 - i / (W * 0.62)))))
    im = Image.alpha_composite(im.convert("RGBA"), veil).convert("RGB")

    d = ImageDraw.Draw(im, "RGBA")
    topbar(d, tag, "%s:%04.1f" % (ch, t))
    x = 110 if side == "left" else W - 110 - 900
    # 标题逐字未必要，直接淡入
    a = min(1.0, max(0.0, (t - 0.05) / 0.35))
    d.text((x, 300), title, font=F(FB, 84), fill=(240, 238, 232, int(255 * a)))
    d.line([(x, 412), (x + int(120 * a), 412)], fill=AMBER, width=6)
    y = 470
    for i, k in enumerate(keys):
        t0 = 0.5 + i * 0.45
        if t >= t0:
            aa = min(1.0, (t - t0) / 0.3)
            d.text((x, y), k, font=F(FB, 44), fill=(226, 228, 232, int(245 * aa)))
        y += 84
    if cap:
        caption(im, cap)
    return im


def main():
    os.makedirs(V2, exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    if mode == "plate" and len(sys.argv) > 2:
        p = sys.argv[2]
        seg_plate(4.0, 6.0, p, "这台机器，装在哪", ["先看机房", "再看电和网", "最后才谈卡"],
                  "场景 / PLATE").save(os.path.join(V2, "p_plate.png"))
        print("SAVED p_plate")
        return
    if mode == "preview":
        for name, fn in (("p_fail", lambda: seg_fail(6.2, 8.64)),
                         ("p_probe", lambda: seg_probe(6.0, 8.06)),
                         ("p_calc", lambda: seg_calc(5.4, 8.33)),
                         ("p_vs", lambda: seg_vs(4.6, 6.24))):
            fn().save(os.path.join(V2, name + ".png"))
            print("SAVED", name)
        seg_person(3.0, 5.26, os.path.join(ROOT, "work", "qc3_f60.png"),
                   "14B / 16G 能跑吗", ["点开就真跑", "实测不猜", "一次装好"], "钩子 / HOOK",
                   "十一 G 跑十四 B？我这台十六 G，开给你看").save(os.path.join(V2, "p_hook.png"))
        print("SAVED p_hook")


if __name__ == "__main__":
    main()


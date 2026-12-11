# -*- coding: utf-8 -*-
"""画布皮肤库：8 套深底皮肤，按题材选一套，段函数不用动也能直接用。

为什么要多套：同一条流水线反复出片，观众三秒就认出"又是那个模板"，完播率掉。
每期换皮肤（纹理、强调色、顶栏语义），骨架保持不变——这是对标博主能连更还不腻的原因。

统一约束（保证段函数可复用）：
  - 全部深底（亮度 < 40），亮色文字直接可读；
  - 返回 (Image, accent)，accent 建议给段函数替换 CYAN；
  - 1920x1080，不画任何文字（文字由段函数画，便于按 t 做动效）。

用法：
  from skins import get
  canvas, accent = get("blueprint")()
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1920, 1080

CYAN = (53, 208, 192)
BLUE = (86, 156, 232)
VIOLET = (150, 132, 240)
AMBER = (242, 181, 68)
TEAL = (60, 210, 178)
PINK = (232, 120, 150)
LIME = (150, 206, 90)
ORANGE = (240, 150, 80)


def _grad(c0, c1):
    a = np.zeros((H, W, 3), np.float32)
    for y in range(H):
        t = y / H
        a[y, :] = np.array(c0) * (1 - t) + np.array(c1) * t
    return Image.fromarray(a.astype(np.uint8))


def _glow(im, box, color, alpha, blur=160):
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(gl)
    d.ellipse(box, fill=color + (alpha,))
    gl = gl.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(im.convert("RGBA"), gl).convert("RGB")


def terminal():
    """终端/监控：青绿光晕 + 80px 网格。硬件、跑模型、显存、算力。"""
    im = _grad((9, 11, 14), (17, 21, 27))
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill=(255, 255, 255, 5))
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 5))
    im = _glow(im, [-400, -500, 900, 500], CYAN, 16)
    return im, CYAN


def blueprint():
    """工程蓝图：深靛底 + 双线网格 + 边角刻度。架构、部署、网络、选型。"""
    im = _grad((10, 14, 24), (14, 20, 33))
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 40):
        d.line([(x, 0), (x, H)], fill=(120, 170, 235, 7))
    for y in range(0, H, 40):
        d.line([(0, y), (W, y)], fill=(120, 170, 235, 7))
    for x in range(0, W, 200):
        d.line([(x, 0), (x, H)], fill=(120, 170, 235, 16))
    for y in range(0, H, 200):
        d.line([(0, y), (W, y)], fill=(120, 170, 235, 16))
    for i in range(0, W, 200):
        d.line([(i, 0), (i, 14)], fill=(150, 195, 245, 90), width=2)
        d.line([(i, H - 14), (i, H)], fill=(150, 195, 245, 90), width=2)
    im = _glow(im, [-300, -400, 800, 500], BLUE, 14)
    return im, BLUE


def dashboard():
    """大屏驾驶舱：紫光晕 + 细横线 + 顶部进度槽。数据、运营、增长、投放结果。"""
    im = _grad((13, 10, 20), (19, 15, 28))
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(0, H, 6):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 3))
    for x in range(0, W, 160):
        d.line([(x, 0), (x, H)], fill=(255, 255, 255, 4))
    d.rectangle([0, 0, W, 6], fill=(30, 22, 40, 255))
    im = _glow(im, [-500, -600, 1000, 500], VIOLET, 18)
    return im, VIOLET


def code():
    """编辑器：紫黑 + 左侧行号栏 + 行高线。开发、API 对接、SDK、报错排查。"""
    im = _grad((14, 12, 20), (18, 16, 26))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, 0, 92, H], fill=(255, 255, 255, 6))
    d.line([(92, 0), (92, H)], fill=(255, 255, 255, 14))
    for y in range(120, H, 36):
        d.line([(92, y), (W, y)], fill=(255, 255, 255, 3))
    im = _glow(im, [-400, -500, 700, 600], (150, 132, 240), 14)
    return im, LIME


def film():
    """影视遮幅：纯黑 + 上下遮幅 + 胶片齿孔。AI 视频、运镜、角色、成片。"""
    im = Image.new("RGB", (W, H), (8, 8, 10))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(0, W, 46):
        d.rounded_rectangle([i + 8, 10, i + 34, 46], 6, fill=(30, 30, 34, 255))
        d.rounded_rectangle([i + 8, H - 46, i + 34, H - 10], 6, fill=(30, 30, 34, 255))
    d.rectangle([0, 46, W, 96], fill=(0, 0, 0, 190))
    d.rectangle([0, H - 96, W, H - 46], fill=(0, 0, 0, 190))
    im = _glow(im, [-300, -300, 700, 700], AMBER, 10, blur=200)
    return im, AMBER


def studio():
    """录音棚：暖棕底 + 波形条纹。口播、配音、音色、声音质感。"""
    im = _grad((22, 16, 12), (14, 11, 9))
    d = ImageDraw.Draw(im, "RGBA")
    rng = np.random.default_rng(3)
    for x in range(0, W, 8):
        h = int(10 + 46 * abs(math.sin(x / 90.0)) * (0.7 + 0.3 * rng.random()))
        d.line([(x, H // 2 - h), (x, H // 2 + h)], fill=(240, 170, 110, 12))
    im = _glow(im, [-400, -400, 800, 700], ORANGE, 16)
    return im, ORANGE


def lab():
    """实验室：冷灰底 + 标尺刻度 + 十字准星。评测、对比、参数、拆机。"""
    im = _grad((12, 14, 16), (18, 21, 24))
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 20):
        h = 22 if x % 100 == 0 else 11
        d.line([(x, 46), (x, 46 + h)], fill=(190, 200, 210, 26))
        d.line([(x, H - 46 - h), (x, H - 46)], fill=(190, 200, 210, 26))
    for y in range(46, H - 46, 20):
        w = 22 if y % 100 == 0 else 11
        d.line([(0, y), (w, y)], fill=(190, 200, 210, 18))
        d.line([(W - w, y), (W, y)], fill=(190, 200, 210, 18))
    im = _glow(im, [-500, -600, 900, 500], TEAL, 12)
    return im, TEAL


def nightmap():
    """夜地图：深墨绿 + 散点城市光。获客、地域、投放、跨境外贸。"""
    im = _grad((8, 13, 13), (11, 18, 17))
    d = ImageDraw.Draw(im, "RGBA")
    rng = np.random.default_rng(11)
    for _ in range(420):
        x, y = rng.integers(0, W), rng.integers(0, H)
        r = int(rng.integers(1, 3))
        d.ellipse([x, y, x + r, y + r], fill=(90, 200, 175, int(rng.integers(18, 60))))
    for y in range(0, H, 120):
        d.line([(0, y), (W, y)], fill=(60, 140, 130, 8))
    im = _glow(im, [-300, -400, 900, 600], (60, 200, 170), 14)
    return im, (72, 205, 170)


REGISTRY = {
    "terminal": terminal,
    "blueprint": blueprint,
    "dashboard": dashboard,
    "code": code,
    "film": film,
    "studio": studio,
    "lab": lab,
    "nightmap": nightmap,
}

# ---------------- 参数化皮肤：12 种底纹 × 8 组配色 = 96 套 ----------------
# 为什么这么做：题材一多，手写皮肤跟不上。底纹（结构）和配色（情绪）是两件独立的事，
# 拆开组合就能覆盖绝大多数题材，命名 <pattern>-<palette>，配方里直接写。
PALETTES = {
    "cyan": ((9, 11, 14), (17, 21, 27), CYAN),
    "blue": ((10, 14, 24), (14, 20, 33), BLUE),
    "violet": ((13, 10, 20), (19, 15, 28), VIOLET),
    "amber": ((18, 13, 9), (25, 19, 13), AMBER),
    "teal": ((8, 15, 15), (11, 22, 20), (60, 210, 178)),
    "lime": ((11, 15, 10), (16, 22, 14), LIME),
    "rose": ((18, 10, 14), (25, 14, 19), PINK),
    "ice": ((10, 13, 17), (16, 20, 26), (160, 200, 230)),
}


def _base(pal):
    return _grad(pal[0], pal[1])


def _p_grid(im, ac, rng):
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill=ac + (5,))
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=ac + (5,))
    return im


def _p_micro(im, ac, rng):
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 16):
        d.line([(x, 0), (x, H)], fill=(255, 255, 255, 3))
    for y in range(0, H, 16):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 3))
    for x in range(0, W, 160):
        d.line([(x, 0), (x, H)], fill=ac + (10,))
    return im


def _p_dots(im, ac, rng):
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(0, H, 24):
        for x in range(0, W, 24):
            d.point((x, y), fill=(255, 255, 255, 26))
    return im


def _p_scan(im, ac, rng):
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(0, H, 4):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 7))
    return im


def _p_ticks(im, ac, rng):
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 20):
        h = 26 if x % 100 == 0 else 12
        d.line([(x, 46), (x, 46 + h)], fill=ac + (34,))
        d.line([(x, H - 46 - h), (x, H - 46)], fill=ac + (34,))
    for y in range(46, H - 46, 20):
        w = 26 if y % 100 == 0 else 12
        d.line([(0, y), (w, y)], fill=ac + (20,))
        d.line([(W - w, y), (W, y)], fill=ac + (20,))
    return im


def _p_wave(im, ac, rng):
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 6):
        h = int(8 + 42 * abs(math.sin(x / 78.0)) * (0.65 + 0.35 * rng.random()))
        d.line([(x, H // 2 - h), (x, H // 2 + h)], fill=ac + (12,))
    return im


def _p_film(im, ac, rng):
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(0, W, 46):
        d.rounded_rectangle([i + 8, 10, i + 34, 46], 6, fill=(30, 30, 34, 255))
        d.rounded_rectangle([i + 8, H - 46, i + 34, H - 10], 6, fill=(30, 30, 34, 255))
    d.rectangle([0, 46, W, 86], fill=(0, 0, 0, 170))
    d.rectangle([0, H - 86, W, H - 46], fill=(0, 0, 0, 170))
    return im


def _p_contour(im, ac, rng):
    d = ImageDraw.Draw(im, "RGBA")
    for k in range(0, 26):
        y0 = 40 + k * 42
        pts = [((x), y0 + 26 * math.sin(x / 260.0 + k * 0.28)) for x in range(0, W, 12)]
        d.line(pts, fill=ac + (12,), width=2)
    return im


def _p_hex(im, ac, rng):
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(-H, W + H, 90):
        d.line([(x, 0), (x + H, H)], fill=ac + (9,))
        d.line([(x, 0), (x - H, H)], fill=ac + (9,))
    return im


def _p_strips(im, ac, rng):
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 120):
        d.rectangle([x, 0, x + 60, H], fill=(255, 255, 255, 5))
    return im


def _p_noise(im, ac, rng):
    a = np.asarray(im).astype(np.float32)
    a = np.clip(a + rng.normal(0, 4.0, a.shape), 0, 255)
    return Image.fromarray(a.astype(np.uint8))


def _p_vignette(im, ac, rng):
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cy, cx = H / 2, W / 2
    r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2)
    a *= np.clip(1.0 - 0.35 * np.clip(r - 0.45, 0, 1) / 0.75, 0.55, 1.0)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


PATTERNS = {
    "grid": (_p_grid, ((-400, -500, 900, 500), 16, 160)),
    "micro": (_p_micro, ((-300, -400, 800, 600), 12, 170)),
    "dots": (_p_dots, ((-500, -600, 900, 500), 18, 180)),
    "scan": (_p_scan, ((-400, -400, 900, 600), 14, 170)),
    "ticks": (_p_ticks, ((-500, -500, 800, 600), 12, 180)),
    "wave": (_p_wave, ((-400, -600, 900, 700), 14, 170)),
    "film": (_p_film, ((-300, -300, 700, 700), 10, 200)),
    "contour": (_p_contour, ((-400, -500, 900, 600), 13, 170)),
    "hex": (_p_hex, ((-500, -400, 900, 600), 12, 180)),
    "strips": (_p_strips, ((-400, -500, 800, 500), 14, 160)),
    "noise": (_p_noise, ((-300, -400, 800, 500), 14, 170)),
    "vignette": (_p_vignette, ((-400, -500, 900, 500), 12, 170)),
}


def _make(pattern, palette):
    fn, glow = PATTERNS[pattern]
    bg0, bg1, ac = PALETTES[palette]

    def build():
        im = _grad(bg0, bg1)
        im = fn(im, ac, np.random.default_rng(hash((pattern, palette)) % 10000))
        if glow:
            im = _glow(im, glow[0], ac, glow[1], blur=glow[2])
        return im, ac
    return build


for _p in PATTERNS:
    for _k in PALETTES:
        REGISTRY["%s-%s" % (_p, _k)] = _make(_p, _k)


def get(name):
    return REGISTRY.get(name, terminal)


def list_skins():
    return sorted(REGISTRY.keys())

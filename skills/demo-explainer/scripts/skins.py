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


def get(name):
    return REGISTRY.get(name, terminal)

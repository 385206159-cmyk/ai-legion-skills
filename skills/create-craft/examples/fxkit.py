# -*- coding: utf-8 -*-
"""fxkit —— 纸张「页面家具」层：把画面从"干净的排版"变成"被人用手弄过的纸"。
全部静态（不随帧变化，所以不会抖），只在空白区加成，不压内容。
"""
import os
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1920, 1080
BLUE = (27, 77, 255)
RED = (196, 48, 40)
INK2 = (78, 74, 68)
FONT_DIR = r"C:\Windows\Fonts"
_cache = {}


def _font(name, size):
    p = os.path.join(FONT_DIR, name)
    if not os.path.exists(p):
        p = os.path.join(FONT_DIR, "msyh.ttc")
    k = (p, size)
    if k not in _cache:
        from PIL import ImageFont
        _cache[k] = ImageFont.truetype(p, size)
    return _cache[k]


def hand(size=30):
    for n in ("simkai.ttf", "STKAITI.TTF", "msyh.ttc"):
        if os.path.exists(os.path.join(FONT_DIR, n)):
            return _font(n, size)
    return _font("msyh.ttc", size)


def _noise(w, h, seed):
    return np.random.default_rng(seed).standard_normal((h, w))


def pencil_hatch(img, seed=3, n=7, alpha=16):
    """铅笔在纸角试笔：几道平行短线，只在边缘区域"""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    r = random.Random(seed)
    for _ in range(n):
        x = r.randint(120, 300) if r.random() < 0.5 else r.randint(1500, 1780)
        y = r.randint(160, 980)
        L = r.randint(40, 110)
        ang = r.uniform(-0.5, 0.5)
        d.line([(x, y), (x + L * math.cos(ang), y + L * math.sin(ang))],
               fill=INK2 + (alpha + r.randint(0, 12),), width=r.choice([1, 1, 2]))
    lay = lay.filter(ImageFilter.GaussianBlur(0.6))
    img.paste(lay, (0, 0), lay)


def coffee_ring(img, cx=1770, cy=960, r=54):
    """咖啡杯底留下的淡锈圈，压在桌面上（不是纸上）"""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for k, wd in ((1.0, 3), (0.92, 1)):
        d.ellipse([cx - r * k, cy - r * k * 0.86, cx + r * k, cy + r * k * 0.86],
                  outline=(120, 82, 44, 26 if k < 1 else 34), width=wd)
    d.ellipse([cx - r * 0.7, cy - r * 0.6, cx + r * 0.7, cy + r * 0.6], fill=(140, 104, 62, 6))
    lay = lay.filter(ImageFilter.GaussianBlur(1.4))
    img.paste(lay, (0, 0), lay)


def clip(img, x, y, angle=8, scale=1.0):
    """回形针夹在纸的上沿"""
    w, h = int(46 * scale), int(104 * scale)
    lay = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ox, oy = 20, 20
    d.rounded_rectangle([ox + 8, oy, ox + w - 8, oy + h], 16, outline=(176, 178, 182, 255), width=5)
    d.rounded_rectangle([ox + 16, oy + 18, ox + w - 16, oy + h - 26], 12, outline=(198, 200, 204, 235), width=4)
    sh = lay.filter(ImageFilter.GaussianBlur(3))
    aa = sh.split()[3].point(lambda v: int(v * 0.35))
    sh.putalpha(aa)
    lay = lay.rotate(angle, expand=True, resample=Image.BICUBIC)
    sh = sh.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(sh, (x + 6, y + 8), sh)
    img.paste(lay, (x, y), lay)


def pen(img, x, y, angle=28, scale=1.0):
    """一支笔斜放在桌面上"""
    L, Wd = int(430 * scale), int(18 * scale)
    lay = Image.new("RGBA", (L + 60, Wd + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    o = 30
    d.rounded_rectangle([o, o, o + L - 70, o + Wd], 9, fill=(24, 26, 30, 250))
    d.rounded_rectangle([o + 10, o + 4, o + L - 90, o + 8], 3, fill=(86, 90, 98, 190))
    d.polygon([(o + L - 70, o), (o + L - 8, o + Wd // 2), (o + L - 70, o + Wd)], fill=(196, 190, 176, 250))
    d.polygon([(o + L - 40, o + 5), (o + L - 8, o + Wd // 2), (o + L - 40, o + Wd - 5)], fill=(52, 52, 56, 255))
    d.rounded_rectangle([o + 6, o + 2, o + 60, o + Wd - 2], 6, fill=(150, 154, 162, 255))
    sh = lay.filter(ImageFilter.GaussianBlur(5))
    sh.putalpha(sh.split()[3].point(lambda v: int(v * 0.4)))
    lay = lay.rotate(angle, expand=True, resample=Image.BICUBIC)
    sh = sh.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(sh, (x + 10, y + 14), sh)
    img.paste(lay, (x, y), lay)


def note(img, text, x, y, color=BLUE, size=30, angle=-3.5, arrow=None, box=False):
    """手写旁注（可带一个手绘箭头指向证据）"""
    f = hand(size)
    tw = int(f.getlength(text)) + 28
    th = size + 26
    lay = Image.new("RGBA", (tw + 80, th + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.text((40, 40), text, font=f, fill=color + (238,), stroke_width=1, stroke_fill=color + (150,))
    if box:
        d.rounded_rectangle([34, 34, 34 + tw, 34 + th - 6], 10, outline=color + (150,), width=2)
    lay = lay.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(lay, (x, y), lay)
    if arrow:
        ax, ay = arrow[0] - x, arrow[1] - y
        bx, by = tw // 2 + 30 - x, th // 2 + 30 - y
        al = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ad = ImageDraw.Draw(al)
        app = ImageDraw.Draw(img, "RGBA")
        sx, sy = x + bx, y + by
        mx, my = (sx + arrow[0]) / 2, (sy + arrow[1]) / 2 - 40
        pts = []
        for i in range(21):
            u = i / 20
            pts.append(((1 - u) ** 2 * sx + 2 * (1 - u) * u * mx + u * u * arrow[0],
                        (1 - u) ** 2 * sy + 2 * (1 - u) * u * my + u * u * arrow[1]))
        ad.line(pts, fill=color + (200,), width=3)
        tip = pts[-1]
        prev = pts[-4]
        ang = math.atan2(tip[1] - prev[1], tip[0] - prev[0])
        for s in (+1, -1):
            ad.line([tip, (tip[0] - 20 * math.cos(ang - s * 0.42), tip[1] - 20 * math.sin(ang - s * 0.42))],
                    fill=color + (200,), width=3)
        img.paste(al, (0, 0), al)


def decorate(img, mode):
    """按场次加不同的页面家具（一律画在空白区，箭头不超过 260px，别横穿证据卡）"""
    if mode == "hook":
        pencil_hatch(img, seed=11, n=6)
        clip(img, 1330, 18, angle=7)
        note(img, "第 3 次才过", 1120, 596, BLUE, 34, -4)
        coffee_ring(img, 1800, 770, 46)
    elif mode == "oom":
        pencil_hatch(img, seed=22, n=5)
        clip(img, 1150, 18, angle=-6)
        note(img, "40G 塞 24G，必然炸", 180, 700, BLUE, 32, -3)
    elif mode == "ver":
        pencil_hatch(img, seed=33, n=6)
        note(img, "驱动比 torch 旧一档", 150, 700, BLUE, 32, -3)
    elif mode == "quant":
        pencil_hatch(img, seed=44, n=6)
        note(img, "11 ＜ 24，够用", 430, 650, BLUE, 34, -4, box=True)
    elif mode == "end":
        pen(img, 1400, 772, angle=-20, scale=0.95)
        pencil_hatch(img, seed=55, n=4)
    return img

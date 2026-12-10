# -*- coding: utf-8 -*-
"""
matkit —— 科普手册风的"素材件"工厂（纯本地 PIL/numpy，无外部贴图依赖）
每个函数都返回可直接 composite 的 RGBA 图，保证：统一光源（左上 45°）、统一投影方向、
统一纸纹尺度（1x 与 2x 下颗粒一致）、统一边缘毛度。

用法：
    import matkit as mk
    desk = mk.desk_plate(1920, 1080)          # 桌面背景（暗角 + 木纹 + 颗粒）
    page = mk.paper_page(1920, 1080)          # 一张带毛边的纸页（RGBA）
    tape = mk.tape(150, 44, -4)               # 半透明和纸胶带
    note = mk.note_card(480, 260, lines=None) # 带卷角与投影的便签
    st   = mk.stamp("版本冲突", 300)           # 红章（带油墨缺失）
    mk.shadow(layer, blur=18, dy=14)          # 统一投影
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

F_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
F_REG = r"C:\Windows\Fonts\msyh.ttc"

PAPER = (244, 240, 230)
INK = (26, 26, 26)


def _rng(seed):
    return np.random.default_rng(seed)


def _fiber_noise(w, h, seed=3, scale=1.0):
    """多倍频噪声：细纤维 + 中频起伏 + 低频污渍"""
    r = _rng(seed)
    acc = np.zeros((h, w), np.float32)
    for oct_, amp in [(1, 1.0), (2, 0.55), (4, 0.3), (8, 0.18), (16, 0.1)]:
        sw, sh = max(2, int(w / (24 * oct_ / scale))), max(2, int(h / (24 * oct_ / scale)))
        n = r.normal(0, 1, (sh, sw)).astype(np.float32)
        n = np.array(Image.fromarray(((n - n.min()) / (float(n.max() - n.min()) + 1e-9) * 255).astype(np.uint8))
                     .resize((w, h), Image.BICUBIC), np.float32) / 255.0
        acc += (n - 0.5) * amp
    return acc


def paper_texture(w, h, base=PAPER, seed=3, grain=5.0, fiber=3.4):
    tex = _fiber_noise(w, h, seed)
    arr = np.zeros((h, w, 3), np.float32)
    arr[:, :] = base
    arr += (tex * fiber)[..., None]
    r = _rng(seed + 1)
    arr += r.normal(0, grain, (h, w, 1))
    # 极淡的横向纸帘纹
    y = np.arange(h, dtype=np.float32) / h
    arr += (np.sin(y * 210 + 1.7) * 0.9)[:, None, None]
    return np.clip(arr, 0, 255)


def _deckle_mask(w, h, inset=52, rough=9, seed=7):
    """纸页毛边遮罩：上下左右各自一条低频起伏的边，用"行掩码 × 列掩码"取交，
    避免多边形路径在四角画出楔形白块"""
    r = _rng(seed)

    def edge(n, amp):
        k = np.linspace(0, 3.1, n)
        v = (np.sin(k * 5 + r.uniform(0, 6)) * 0.5 + np.sin(k * 13 + r.uniform(0, 6)) * 0.3
             + r.normal(0, 0.18, n))
        return (v * amp).astype(np.float32)

    top = inset + edge(w, rough)
    bot = inset + edge(w, rough)
    lef = inset + edge(h, rough)
    rig = inset + edge(h, rough)
    ys = np.arange(h)[:, None]
    xs = np.arange(w)[None, :]
    row_ok = (ys >= top[None, :]) & (ys <= (h - 1 - bot)[None, :])
    col_ok = (xs >= lef[:, None]) & (xs <= (w - 1 - rig)[:, None])
    m = (row_ok & col_ok).astype(np.uint8) * 255
    return Image.fromarray(m, "L").filter(ImageFilter.GaussianBlur(1.2))


def shadow(layer, blur=18, dy=14, dx=6, opacity=64):
    """统一投影：光来自左上，影落右下"""
    a = layer.split()[-1] if layer.mode == "RGBA" else Image.new("L", layer.size, 255)
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: int(v * opacity / 255)))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.paste(sh, (dx, dy), sh)
    return out


def desk_plate(w, h, seed=11):
    """桌面：暖木色 + 纵向木纹 + 四角暗角 + 颗粒，给纸页提供"放在桌上"的落差"""
    r = _rng(seed)
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    base = np.zeros((h, w, 3), np.float32)
    base[..., 0] = 58 + 26 * (1 - y)
    base[..., 1] = 48 + 20 * (1 - y)
    base[..., 2] = 40 + 15 * (1 - y)
    # 木纹
    grain = (np.sin(x * 180 + np.sin(y * 9) * 3) * 0.5 + np.sin(x * 61 + 2) * 0.5)
    base += (grain * 5.0)[..., None]
    # 暗角
    v = np.clip(((x - 0.5) ** 2 + (y - 0.5) ** 2) * 1.9, 0, 1)
    base *= (1 - v * 0.55)[..., None]
    base += r.normal(0, 3.0, (h, w, 1))
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")


def paper_page(w, h, seed=5, inset=52, base=PAPER):
    tex = paper_texture(w, h, base=base, seed=seed)
    img = Image.fromarray(tex.astype(np.uint8)).convert("RGBA")
    mask = _deckle_mask(w, h, inset=inset, seed=seed + 2)
    img.putalpha(mask)
    # 纸边缘的轻微压暗（厚度感）
    edge_dark = Image.new("L", (w, h), 0)
    ImageDraw.Draw(edge_dark).rectangle([inset, inset, w - inset, h - inset], outline=255, width=10)
    edge_dark = edge_dark.filter(ImageFilter.GaussianBlur(7))
    dark = Image.new("RGBA", (w, h), (120, 110, 96, 0))
    dark.putalpha(edge_dark.point(lambda v: int(v * 0.16)))
    return Image.alpha_composite(img, dark)


def grid_lines(size, step=72, alpha=26, color=(120, 112, 96)):
    w, h = size
    lay = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for y in range(0, h, step):
        d.line([(0, y), (w, y)], fill=color + (alpha,), width=1)
    for x in range(0, w, step):
        d.line([(x, 0), (x, h)], fill=color + (alpha,), width=1)
    return lay


def tape(w, h, angle=-4, color=(250, 243, 212, 196), seed=21):
    """和纸胶带：半透明、两端锯齿、内部纤维"""
    lay = Image.new("RGBA", (w, h), color)
    r = _rng(seed)
    teeth = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(teeth)
    for yy in range(0, h):
        cut = int(abs(math.sin(yy * 0.9 + r.uniform(0, 1))) * 3)
        d.line([(0, yy), (cut, yy)], fill=0)
        d.line([(w - cut, yy), (w, yy)], fill=0)
    lay.putalpha(Image.composite(lay.split()[-1], Image.new("L", (w, h), 0), teeth))
    # 纤维 + 亮度不均
    fib = Image.fromarray(((_fiber_noise(w, h, seed) + 0.5) * 255).astype(np.uint8))
    fib = fib.convert("RGBA")
    fib.putalpha(26)
    lay = Image.alpha_composite(lay, fib)
    return lay.rotate(angle, expand=True, resample=Image.BICUBIC)


def note_card(w, h, lines=0, angle=-2.4, seed=31, base=(250, 247, 236)):
    """便签：圆角 + 右下卷角 + 淡横线 + 投影"""
    card = Image.new("RGBA", (w, h), base + (255,))
    tex = paper_texture(w, h, base=base, seed=seed, grain=3.0, fiber=2.2)
    card = Image.fromarray(tex.astype(np.uint8)).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 6, fill=255)
    card.putalpha(m)
    d = ImageDraw.Draw(card, "RGBA")
    for i in range(lines):
        y = int(h * 0.28) + i * 46
        d.line([(26, y), (w - 30, y)], fill=(120, 116, 106, 46), width=1)
    # 卷角
    c = 26
    d.polygon([(w - c, h), (w, h - c), (w, h)], fill=(228, 222, 208, 255))
    d.line([(w - c, h), (w, h - c)], fill=(196, 188, 172, 200), width=1)
    card = card.rotate(angle, expand=True, resample=Image.BICUBIC)
    return card


def stamp(text, size=300, angle=-8, color=(228, 69, 58), font_path=F_BOLD):
    """红章：字 + 双框，油墨按噪声缺失"""
    pad = int(size * 0.18)
    S = size + pad * 2
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle([pad, pad, pad + size, pad + size], outline=color + (255,), width=max(4, size // 46))
    d.rectangle([pad + 9, pad + 9, pad + size - 9, pad + size - 9],
                outline=color + (190,), width=max(2, size // 90))
    fs = int(size * (0.34 if len(text) <= 4 else 0.24))
    f = ImageFont.truetype(font_path, fs)
    bb = d.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((S - tw) // 2 - bb[0], (S - th) // 2 - bb[1]), text, font=f, fill=color + (255,))
    # 油墨缺失
    n = Image.fromarray(((_fiber_noise(S, S, 77) + 0.5) * 255).astype(np.uint8))
    n = n.point(lambda v: 255 if v > 168 else int(v * 0.55))
    a = lay.split()[-1].point(lambda v: int(v * 0.92))
    lay.putalpha(Image.composite(a, a.point(lambda v: int(v * 0.55)), n))
    return lay.rotate(angle, expand=True, resample=Image.BICUBIC)


def marker(width, height=34, color=(215, 255, 62), angle=-0.6, seed=41):
    """荧光笔：两端收笔 + 中段叠色不均"""
    lay = Image.new("RGBA", (width, height), color + (150,))
    r = _rng(seed)
    m = Image.new("L", (width, height), 255)
    d = ImageDraw.Draw(m)
    for yy in range(height):
        k = int(abs(yy - height / 2) / (height / 2) * 6)
        d.line([(k + 3, yy), (width - k - 3, yy)], fill=255)
    d.rectangle([0, 0, 10, height], fill=0)
    d.rectangle([width - 14, 0, width, height], fill=0)
    m = m.filter(ImageFilter.GaussianBlur(3))
    lay.putalpha(m.point(lambda v: int(v * 0.62)))
    streak = Image.fromarray(((_fiber_noise(width, height, seed + 1) + 0.5) * 255).astype(np.uint8))
    streak = streak.convert("RGBA")
    streak.putalpha(30)
    lay = Image.alpha_composite(lay, streak)
    return lay.rotate(angle, expand=True, resample=Image.BICUBIC)


def photo_card(photo, border=14, tape_top=None, label=None, font=None):
    """拍立得照片卡：白卡 + 内白边 + 统一投影（数字人/截图都走这个）"""
    w, h = photo.size
    cw, ch = w + border * 2, h + border * 2
    card = Image.new("RGBA", (cw, ch), (252, 250, 244, 255))
    card.paste(photo.convert("RGB"), (border, border))
    d = ImageDraw.Draw(card, "RGBA")
    d.rectangle([border - 1, border - 1, border + w, border + h], outline=(214, 208, 194, 160), width=1)
    return card

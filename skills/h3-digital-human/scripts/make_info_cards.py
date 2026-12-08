# -*- coding: utf-8 -*-
"""《698》科普版信息卡 v2：整幅构图重排（上中信息、底部页脚），block 逐块出现。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 24
B = r"F:\cc\products\_dsh_home\out\duanju_s1\film"
FB = r"C:\Windows\Fonts\msyhbd.ttc"
FR = r"C:\Windows\Fonts\msyh.ttc"
WHITE = (243, 245, 247)
GOLD = (198, 164, 106)
GREY = (140, 148, 156)
DIM = (178, 185, 192)
BOX = (44, 53, 62)
BOX_G = (62, 53, 36)


def bg():
    top, bot = (35, 42, 49), (16, 21, 26)
    col = np.zeros((H, 1, 3), np.float32)
    for y in range(H):
        t = y / (H - 1)
        for c in range(3):
            col[y, 0, c] = top[c] * (1 - t) + bot[c] * t
    img = np.repeat(col, W, axis=1) + np.random.normal(0, 1.6, (H, W, 1))
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


BASE = bg()


def ctext(d, text, font, y, fill):
    w = d.textbbox((0, 0), text, font=font)[2]
    d.text(((W - w) // 2, y), text, font=font, fill=fill)


def footer(d, text="佑心宁容　建站 / 小程序"):
    d.line([(120, 1640), (W - 120, 1640)], fill=(56, 63, 70), width=1)
    ctext(d, text, ImageFont.truetype(FR, 30), 1666, (118, 126, 134))


def ease(t):
    return 1 - (1 - t) ** 3


def draw_blocks(d, items, t_now):
    for i, (x0, y0, x1, y1, label, fs, fill, at) in enumerate(items):
        p = (t_now - at) / 0.24
        if p <= 0:
            continue
        e = ease(min(1.0, p))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        sc = 0.9 + 0.1 * e
        w, h = (x1 - x0) * sc, (y1 - y0) * sc
        col = tuple(int(c * (0.35 + 0.65 * e)) for c in fill)
        d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                            radius=10, fill=col, outline=(96, 106, 116), width=1)
        f = ImageFont.truetype(FB if fs >= 44 else FR, fs)
        tw = d.textbbox((0, 0), label, font=f)[2]
        th = d.textbbox((0, 0), label, font=f)[3]
        d.text((cx - tw / 2, cy - th / 2 - 5), label, font=f,
               fill=tuple(int(c * e) for c in WHITE))


def make(kind, frames):
    out = os.path.join(B, "cards", kind)
    os.makedirs(out, exist_ok=True)
    for i in range(frames):
        t = i / FPS
        canvas = BASE.copy()
        d = ImageDraw.Draw(canvas)

        if kind == "c0":
            ctext(d, "一个客户的疑问", ImageFont.truetype(FR, 32), 470, GREY)
            ctext(d, "6800 的站", ImageFont.truetype(FB, 100), 568, WHITE)
            ctext(d, "和 1.28 万的站", ImageFont.truetype(FB, 100), 700, WHITE)
            d.line([(W // 2 - 60, 856), (W // 2 + 60, 856)], fill=GOLD, width=2)
            ctext(d, "差在哪？", ImageFont.truetype(FB, 100), 908, GOLD)
            footer(d)

        elif kind == "ca":
            ctext(d, "① 6800 这一档", ImageFont.truetype(FB, 38), 352, GOLD)
            ctext(d, "首页 + 3 个栏目", ImageFont.truetype(FR, 42), 420, DIM)
            items = [(190, 560, 890, 706, "首页", 50, BOX, 0.30)]
            for k in range(3):
                x = 190 + k * 235
                items.append((x, 770, x + 190, 1010, "栏目 %d" % (k + 1), 32, BOX,
                              0.52 + k * 0.16))
            draw_blocks(d, items, t)
            ctext(d, "同一个后台，栏目数不一样", ImageFont.truetype(FR, 32), 1150, GREY)
            footer(d)

        elif kind == "cb":
            ctext(d, "② 1.28 万这一档", ImageFont.truetype(FB, 38), 352, GOLD)
            ctext(d, "首页 + 5 个栏目", ImageFont.truetype(FR, 42), 420, DIM)
            items = [(190, 560, 890, 706, "首页", 50, BOX_G, 0.26)]
            for k in range(5):
                x = 105 + k * 165
                items.append((x, 770, x + 150, 1010, "栏目 %d" % (k + 1), 30, BOX_G,
                              0.44 + k * 0.13))
            draw_blocks(d, items, t)
            if t > 2.35:
                ctext(d, "后台自己改，改完不用求人", ImageFont.truetype(FB, 36), 1150, GOLD)
            else:
                ctext(d, "栏目数 3 → 5，差价就在这", ImageFont.truetype(FR, 32), 1150, GREY)
            footer(d)

        elif kind == "cend":
            ctext(d, "佑 心 宁 容", ImageFont.truetype(FR, 34), 420, DIM)
            d.line([(W // 2 - 40, 486), (W // 2 + 40, 486)], fill=GOLD, width=2)
            ctext(d, "这个价，", ImageFont.truetype(FB, 66), 540, WHITE)
            ctext(d, "就这个交付", ImageFont.truetype(FB, 66), 636, WHITE)
            ctext(d, "工期 7–12 个工作日", ImageFont.truetype(FR, 38), 764, GOLD)
            if t > 0.85:
                ctext(d, "官网 6800 起　标准站 1.28 万（含 5 栏目）",
                      ImageFont.truetype(FR, 36), 1148, DIM)
                ctext(d, "小程序 3000 起　域名服务器另算",
                      ImageFont.truetype(FR, 36), 1214, GREY)
            footer(d, "佑心宁容　建站 · 小程序 · 域名服务器另算")

        canvas.save(os.path.join(out, "f_%04d.png" % (i + 1)))
    print(kind, frames, out)


if __name__ == "__main__":
    make("c0", 53)
    make("ca", 76)
    make("cb", 82)
    make("cend", 66)

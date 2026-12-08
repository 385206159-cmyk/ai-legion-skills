# -*- coding: utf-8 -*-
"""落幅卡：1.5s / 36 帧。冷灰蓝渐变底（与人物镜同色系，不纯黑），四行排布，价格分行不超框。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
OUT = r"F:\cc\products\_dsh_home\out\duanju_s1\film\card"
F_B = r"C:\Windows\Fonts\msyhbd.ttc"
F_R = r"C:\Windows\Fonts\msyh.ttc"
GOLD = (198, 164, 106)
WHITE = (240, 242, 245)
GREY = (140, 148, 156)
DMID = (196, 201, 206)

os.makedirs(OUT, exist_ok=True)


def gradient_bg():
    top, bot = (35, 42, 49), (16, 21, 26)
    col = np.zeros((H, 1, 3), np.float32)
    for y in range(H):
        t = y / (H - 1)
        for c in range(3):
            col[y, 0, c] = top[c] * (1 - t) + bot[c] * t
    img = np.repeat(col, W, axis=1) + np.random.normal(0, 2.0, (H, W, 1))
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


base = gradient_bg()
d = ImageDraw.Draw(base)

f_brand = ImageFont.truetype(F_R, 40)
f_h1 = ImageFont.truetype(F_B, 66)
f_price = ImageFont.truetype(F_R, 40)
f_note = ImageFont.truetype(F_R, 34)


def center(text, font, y, fill):
    w = d.textbbox((0, 0), text, font=font)[2]
    d.text(((W - w) // 2, y), text, font=font, fill=fill)


# 品牌
center("佑 心 宁 容", f_brand, 560, DMID)
d.line([(W // 2 - 40, 630), (W // 2 + 40, 630)], fill=GOLD, width=2)

# 主标语（两行）
center("建站这件事", f_h1, 690, WHITE)
center("交付比报价重要", f_h1, 790, WHITE)

# 价格（三项各一行，绝不超框）
center("官网 · 6800 起", f_price, 960, GOLD)
center("标准站 · 1.28 万（含 5 栏目）", f_price, 1024, GOLD)
center("小程序 · 3000 起", f_price, 1088, GOLD)

# 工期限定
d.line([(W // 2 - 210, 1170), (W // 2 + 210, 1170)], fill=(70, 78, 86), width=1)
center("工期 7–12 个工作日｜域名服务器另算", f_note, 1200, GREY)

bg0 = base.copy()
for i in range(36):
    a = min(1.0, (i + 1) / 10.0)
    out = Image.blend(gradient_bg(), base, a)
    out.save(os.path.join(OUT, "f_%04d.png" % (i + 1)))
print("card done 36")

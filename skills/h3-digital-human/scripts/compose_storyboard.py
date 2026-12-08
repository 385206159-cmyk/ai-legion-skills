# -*- coding: utf-8 -*-
"""《698》整片单镜合成：人物方图放中间，上下用冷灰蓝渐变补足竖版，底部挂字幕。

设计口径：
- 背景不用人物自身模糊复制（会出叠影、拼缝），改用 #232A31 → #12171C 的竖向渐变 + 轻噪点。
- 人物块顶部 y=230，左右铺满 1080（没有左右拼缝），上下各羽化 60px。
- 字幕 y=1500，白字 46px + 黑描边。
"""
import argparse, glob, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
FONT = r"C:\Windows\Fonts\msyhbd.ttc"
TOP_C = (35, 42, 49)
BOT_C = (18, 23, 28)
PERSON_TOP = 230


def gradient_bg():
    col = np.zeros((H, 1, 3), np.float32)
    for y in range(H):
        t = y / (H - 1)
        for c in range(3):
            col[y, 0, c] = TOP_C[c] * (1 - t) + BOT_C[c] * t
    img = np.repeat(col, W, axis=1)
    img = img + np.random.normal(0, 2.2, (H, W, 1))
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def paste_feather(canvas, face, top, feather=150):
    w, h = face.size
    yy = np.arange(h, dtype=np.float32)[:, None]
    a_top = np.clip(yy / feather, 0, 1) ** 0.9
    a_bot = np.clip((h - 1 - yy) / feather, 0, 1) ** 0.9
    mask = np.minimum(a_top, a_bot) * 255
    mask = np.repeat(mask, w, axis=1)
    m = Image.fromarray(mask.astype(np.uint8)).filter(ImageFilter.GaussianBlur(22))
    canvas.paste(face, (0, top), m)


def draw_img_text(canvas, text, alpha=255):
    if not text:
        return canvas
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(FONT, 46)
    tw = d.textbbox((0, 0), text, font=f)[2]
    x = (W - tw) // 2
    y = 1500
    d.text((x + 2, y + 2), text, font=f, fill=(0, 0, 0, int(200 * alpha / 255)))
    d.text((x, y), text, font=f, fill=(255, 255, 255, alpha),
           stroke_width=2, stroke_fill=(0, 0, 0, int(220 * alpha / 255)))
    return Image.alpha_composite(canvas.convert("RGBA"), lay).convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True)
    ap.add_argument("--mode", choices=["person", "blank"], default="person")
    ap.add_argument("--sub", default="")
    ap.add_argument("--tag", default="")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    fs = sorted(glob.glob(os.path.join(a.frames, "*.png")))
    n = len(fs)
    bg = gradient_bg()
    for i, p in enumerate(fs):
        src = Image.open(p).convert("RGB")
        if a.mode == "person":
            face = src.resize((1080, 1080), Image.LANCZOS)
            canvas = bg.copy()
            paste_feather(canvas, face, PERSON_TOP)
        else:
            canvas = src.resize((W, H), Image.LANCZOS)
        alpha = 255
        if i < 6:
            alpha = int(255 * i / 6)
        elif i > n - 7:
            alpha = int(255 * max(0, n - i) / 7)
        if a.tag:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dt = ImageDraw.Draw(lay)
            ft = ImageFont.truetype(FONT, 36)
            tw = dt.textbbox((0, 0), a.tag, font=ft)[2]
            tx = (W - tw) // 2
            dt.text((tx, 108), a.tag, font=ft, fill=(198, 164, 106, alpha))
            dt.line([(tx - 26, 168), (tx + tw + 26, 168)],
                    fill=(90, 96, 104, int(alpha * 0.8)), width=1)
            canvas = Image.alpha_composite(canvas.convert("RGBA"), lay).convert("RGB")
        draw_img_text(canvas, a.sub, alpha).save(os.path.join(a.out, "f_%04d.png" % (i + 1)))
    print("composed", n, a.out)


if __name__ == "__main__":
    main()

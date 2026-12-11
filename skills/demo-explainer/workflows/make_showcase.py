# -*- coding: utf-8 -*-
"""把 out/ 里的冒烟产物拼成一张对照图（交付/复盘用）。

    & $py make_showcase.py --out showcase.png
"""
import argparse
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = r"C:\Windows\Fonts\msyh.ttc"
CELL = 620
PAD = 10
LABEL_H = 40


def fit(im, box):
    w, h = im.size
    s = min(box / w, box / h)
    return im.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)


def checker(size, step=24):
    im = Image.new("RGB", (size, size), (58, 58, 62))
    d = ImageDraw.Draw(im)
    for y in range(0, size, step):
        for x in range(0, size, step):
            if (x // step + y // step) % 2 == 0:
                d.rectangle([x, y, x + step, y + step], fill=(78, 78, 84))
    return im


def cell(path, label, note=""):
    im = Image.open(path)
    canvas = Image.new("RGB", (CELL, CELL + LABEL_H), (22, 24, 28))
    if im.mode == "RGBA":
        bg = checker(CELL)
        piece = fit(im, CELL)
        bg.paste(piece, ((CELL - piece.size[0]) // 2, (CELL - piece.size[1]) // 2), piece)
        body = bg
    else:
        body = fit(im.convert("RGB"), CELL)
        tmp = Image.new("RGB", (CELL, CELL), (18, 20, 24))
        tmp.paste(body, ((CELL - body.size[0]) // 2, (CELL - body.size[1]) // 2))
        body = tmp
    canvas.paste(body, (0, 0))
    d = ImageDraw.Draw(canvas)
    f = ImageFont.truetype(FONT, 22)
    d.text((10, CELL + 6), label, font=f, fill=(232, 234, 238))
    if note:
        f2 = ImageFont.truetype(FONT, 17)
        d.text((10 + d.textlength(label, font=f) + 10, CELL + 9), note, font=f2, fill=(140, 200, 160))
    return canvas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "showcase.png"))
    a = ap.parse_args()
    spec = [
        ("t01_smoke_00001_.png", "t01 文生图", "768² 12步 15s"),
        ("t12_smoke_00001_.png", "t12 出图+超分", "3072² 30s"),
        ("t04_smoke_00001_.png", "t04 抠图 RGBA", "棋盘=透明"),
        ("t08_fit_00001_.png", "t08 Qwen 改图", "中文原样保住"),
        ("t09_smoke_00001_.png", "t09 Flux 改图", "中文变乱码"),
        ("t03_smoke_00001_.png", "t03 超分 x4", "768→3072 15s"),
    ]
    items = []
    for fn, label, note in spec:
        p = os.path.join(HERE, "out", fn)
        if os.path.exists(p):
            items.append(cell(p, label, note))
        else:
            print("缺 " + fn)
    if not items:
        raise SystemExit("out/ 里没有产物")
    cols = 3
    rows = (len(items) + cols - 1) // cols
    W = cols * CELL + (cols + 1) * PAD
    H = rows * (CELL + LABEL_H) + (rows + 1) * PAD
    board = Image.new("RGB", (W, H), (12, 13, 16))
    for i, im in enumerate(items):
        r, c = divmod(i, cols)
        board.paste(im, (PAD + c * (CELL + PAD), PAD + r * (CELL + LABEL_H + PAD)))
    board.save(a.out, quality=92)
    print("写出 %s  %dx%d" % (a.out, W, H))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""素材库总览图：28 张缩略图拼成一张 contact sheet（带 id 标签），方便人眼一次看完。"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

LIB = r"F:\cc\products\ai-legion-skills\skills\demo-explainer\library"
OUT = os.path.join(LIB, "contact_sheet.png")
FONT = r"C:\Windows\Fonts\msyh.ttc"

COLS, CW, CH, PAD, LBL = 7, 260, 178, 10, 26

with open(os.path.join(LIB, "index.json"), encoding="utf-8") as f:
    items = json.load(f)["items"]
items.sort(key=lambda r: r["id"])

rows = (len(items) + COLS - 1) // COLS
W = COLS * (CW + PAD) + PAD
H = rows * (CH + LBL + PAD) + PAD
sheet = Image.new("RGB", (W, H), (16, 19, 24))
d = ImageDraw.Draw(sheet)
f = ImageFont.truetype(FONT, 17)

for i, it in enumerate(items):
    r, c = i // COLS, i % COLS
    x = PAD + c * (CW + PAD)
    y = PAD + r * (CH + LBL + PAD)
    im = Image.open(it["path"]).convert("RGB")
    im.thumbnail((CW, CH))
    ox = x + (CW - im.width) // 2
    sheet.paste(im, (ox, y))
    d.text((x, y + CH + 4), "%s  %s" % (it["id"], it["cat"]), font=f, fill=(200, 208, 218))

sheet.save(OUT)
print("SAVED", OUT, sheet.size, "items", len(items))

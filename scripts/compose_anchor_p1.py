# -*- coding: utf-8 -*-
"""
P1 锚版：V8 版式收进安全区，其余结构不动（一次只改一个变量）。
对照 V8 三处不合规：右留白 56(<140)、顶 150(<220)、字幕 58(<64)。
本版：主窗 (60,220,938,900)、字幕 68px y=915 居中于安全区、小窗 420 放 (518,988)。
人物圆角改用 PIL paste（numpy mask 贴图在圆角处会漏出照片角）。
"""
import os, glob, json
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

S = r"F:\cc\products\_dsh_home\out\screen"
mains = sorted(glob.glob(os.path.join(S, "video_frames2", "*.jpg")))
press = sorted(glob.glob(os.path.join(S, "up_def1080", "*.png")))
out_dir = os.path.join(S, "anchor_frames")
os.makedirs(out_dir, exist_ok=True)
for f in glob.glob(os.path.join(out_dir, "*.jpg")):
    os.remove(f)

W, H, FPS = 1080, 1920, 24
DUR = 6.21
N = int(round(DUR * FPS))
MAIN_START = 60

SAFE = (60, 220, 940, 1440)
WIN = (60, 220, 938, 900)
PW, PX, PY = 420, 518, 988
SUB_Y, SUB_PX, RAD = 915, 68, 28

f_sub = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", SUB_PX)
SUBS = [(0.05, 2.70, "一个官网页面，装 8 个板块"),
        (3.05, 6.05, "客户进来先看产品和案例")]
BG = (12, 14, 18)


def fit_min(im, w, h):
    ih, iw = im.shape[:2]
    sc = min(w / iw, h / ih)
    return cv2.resize(im, (int(round(iw * sc)), int(round(ih * sc))), interpolation=cv2.INTER_AREA)


sub_boxes = []
_m = ImageDraw.Draw(Image.new("RGB", (W, H)))
for t0, t1, text in SUBS:
    bb = _m.textbbox((0, 0), text, font=f_sub)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x0 = SAFE[0] + (SAFE[2] - SAFE[0] - tw) // 2
    sub_boxes.append({"t0": t0, "t1": t1, "text": text, "font_px": SUB_PX,
                      "bbox": [x0, SUB_Y, x0 + tw, SUB_Y + th]})

for i in range(N):
    t = i / FPS
    m = cv2.imread(mains[min(MAIN_START + i, len(mains) - 1)])
    bgimg = cv2.GaussianBlur(m, (0, 0), 28)
    canvas = np.clip(bgimg.astype(np.float32) * 0.32 + 8, 0, 255).astype(np.uint8)
    src = m[320:1180, :]
    wx0, wy0, wx1, wy1 = WIN
    zoom = 1.0 + 0.055 * (i / max(1, N - 1))
    cw, ch = int(src.shape[1] / zoom), int(src.shape[0] / zoom)
    cx, cy = (src.shape[1] - cw) // 2, (src.shape[0] - ch) // 2
    crop = src[cy:cy + ch, cx:cx + cw]
    canvas[wy0:wy1, wx0:wx1] = cv2.resize(crop, (wx1 - wx0, wy1 - wy0), interpolation=cv2.INTER_AREA)

    p = cv2.imread(press[i % len(press)])
    small = fit_min(p, PW, PW)
    ph, pw = small.shape[:2]
    ox, oy = PX + (PW - pw) // 2, PY + (PW - ph) // 2

    rc = RAD

    img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    person = Image.fromarray(cv2.cvtColor(small, cv2.COLOR_BGR2RGB)).convert("RGBA")
    msk = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(msk).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=rc, fill=255)
    person.putalpha(msk)
    img.paste(person, (ox, oy), person)

    dr = ImageDraw.Draw(img)
    dr.rectangle([wx0, wy0, wx1, wy1], outline=(72, 80, 92), width=2)
    for t0, t1, text in SUBS:
        if not (t0 <= t < t1):
            continue
        tw = dr.textbbox((0, 0), text, font=f_sub)[2]
        x = SAFE[0] + (SAFE[2] - SAFE[0] - tw) // 2
        for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
            dr.text((x + dx, SUB_Y + dy), text, font=f_sub, fill=(0, 0, 0))
        dr.text((x, SUB_Y), text, font=f_sub, fill=(255, 255, 255))
        break

    cv2.imwrite(os.path.join(out_dir, f"{i:05d}.jpg"),
                cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR),
                [int(cv2.IMWRITE_JPEG_QUALITY), 95])

layout = {
    "canvas": [W, H], "safe_zone": SAFE, "main": list(WIN),
    "person": [PX, PY, PX + PW, PY + PW], "subtitles": sub_boxes,
    "core_info_t": sub_boxes[0]["t0"], "fps": FPS, "dur": DUR,
}
json.dump(layout, open(os.path.join(S, "anchor_layout.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("frames:", len(glob.glob(os.path.join(out_dir, "*.jpg"))), "subs:", len(sub_boxes))

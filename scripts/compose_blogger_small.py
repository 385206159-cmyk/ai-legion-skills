# -*- coding: utf-8 -*-
"""
博主结构 B 版：满屏真页面（窗口框内缓慢滚动）+ 右下角主讲人小窗 + 字幕
人物只占 460px，抖动幅度按 0.43 缩，视觉上几乎不可见。
"""
import os, glob
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

S = r"F:\cc\products\_dsh_home\out\screen"
mains = sorted(glob.glob(os.path.join(S, "video_frames2", "*.jpg")))
press = sorted(glob.glob(os.path.join(S, "up_def1080", "*.png")))
out_dir = os.path.join(S, "blogger_small_frames")
os.makedirs(out_dir, exist_ok=True)

W, H, FPS = 1080, 1920, 24
DUR = 6.21
N = int(round(DUR * FPS))
MAIN_START = 60

font_path = r"C:\Windows\Fonts\msyhbd.ttc"
f_sub = ImageFont.truetype(font_path, 58)
f_title = ImageFont.truetype(font_path, 54)
f_tag = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 34)

SUBS = [(0.05, 2.70, "这条视频不讲价格。"), (3.05, 6.05, "讲一个页面里到底装了什么。")]

WIN = (56, 150, 1024, 935)  # 主窗口
PW = 420                     # 小窗边长
PX, PY = W - PW - 56, H - PW - 56


def fit_min(im, w, h):
    ih, iw = im.shape[:2]
    sc = min(w / iw, h / ih)
    return cv2.resize(im, (int(round(iw * sc)), int(round(ih * sc))), interpolation=cv2.INTER_AREA)


def rounded(im, r=24):
    h, w = im.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    cv2.rectangle(mask, (r, r), (w - r, h - r), 255, -1)
    for c in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)):
        cv2.circle(mask, c, r, 255, -1)
    out = np.zeros((h, w, 3), np.uint8)
    out[mask > 0] = im[mask > 0]
    return out, mask


for i in range(N):
    t = i / FPS
    canvas = np.full((H, W, 3), (12, 14, 18), np.uint8)

    # 主窗口：真页面卡片区在框内缓慢上滚
    m = cv2.imread(mains[min(MAIN_START + i, len(mains) - 1)])
    src = m[150:1010, :]
    wx0, wy0, wx1, wy1 = WIN
    ww, wh = wx1 - wx0, wy1 - wy0
    zoom = 1.0 + 0.055 * (i / max(1, N - 1))
    cw, ch = int(src.shape[1] / zoom), int(src.shape[0] / zoom)
    cx, cy = (src.shape[1] - cw) // 2, (src.shape[0] - ch) // 2
    crop = src[cy:cy + ch, cx:cx + cw]
    canvas[wy0:wy1, wx0:wx1] = cv2.resize(crop, (ww, wh), interpolation=cv2.INTER_AREA)

    # 小窗人物
    p = cv2.imread(press[i % len(press)])
    small = fit_min(p, PW, PW)
    ph, pw = small.shape[:2]
    ox, oy = PX + (PW - pw) // 2, PY + (PW - ph) // 2
    sp, mask = rounded(small, 22)
    canvas[oy:oy + ph, ox:ox + pw][mask > 0] = sp[mask > 0]
    cv2.rectangle(canvas, (ox - 2, oy - 2), (ox + pw + 1, oy + ph + 1), (86, 94, 106), 2)

    img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    dr = ImageDraw.Draw(img)
    dr.text((60, 52), "真实页面 · 出厂记录", font=f_tag, fill=(150, 158, 170))
    dr.text((58, 92), "这个页面里装了什么", font=f_title, fill=(255, 255, 255))
    dr.rectangle([wx0, wy0, wx1, wy1], outline=(72, 80, 92), width=2)
    for t0, t1, text in SUBS:
        if t0 <= t < t1:
            bb = dr.textbbox((0, 0), text, font=f_sub)
            x = (W - (bb[2] - bb[0])) // 2
            y = 1030
            for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
                dr.text((x + dx, y + dy), text, font=f_sub, fill=(0, 0, 0))
            dr.text((x, y), text, font=f_sub, fill=(255, 255, 255))
            break

    cv2.imwrite(os.path.join(out_dir, f"{i:05d}.jpg"),
                cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR),
                [int(cv2.IMWRITE_JPEG_QUALITY), 95])

print("done", len(glob.glob(os.path.join(out_dir, "*.jpg"))))


# -*- coding: utf-8 -*-
"""
博主结构版样片：上方真实页面在动 + 下方主讲人半身 + 字幕
- 主画面 video_frames2（V4 真页面逐帧录制，1080×1920）
- 主讲人 up_def1080（H3 24fps 原生，已去闪+超分，1080×1080）
- 音轨 o1(2.551s) + 0.45s 静 + o2(2.887s)
"""
import os, glob, json
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

S = r"F:\cc\products\_dsh_home\out\screen"
main_dir = os.path.join(S, "video_frames2")
pres_dir = os.path.join(S, "up_def1080")
out_dir = os.path.join(S, "blogger_frames")
os.makedirs(out_dir, exist_ok=True)

W, H = 1080, 1920
TOP_H = 940
FPS = 24
DUR = 6.21
N = int(round(DUR * FPS))  # 149

MAIN_START = 60

mains = sorted(glob.glob(os.path.join(main_dir, "*.jpg")))
press = sorted(glob.glob(os.path.join(pres_dir, "*.png")))
print("main frames", len(mains), "presenter frames", len(press), "target", N)

font_path = r"C:\Windows\Fonts\msyhbd.ttc"
f_sub = ImageFont.truetype(font_path, 58)
f_title = ImageFont.truetype(font_path, 52)
f_tag = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 34)

SUBS = [
    (0.05, 2.70, "这条视频不讲价格。"),
    (3.05, 6.05, "讲一个页面里到底装了什么。"),
]


def cover(im, w, h):
    ih, iw = im.shape[:2]
    sc = max(w / iw, h / ih)
    im2 = cv2.resize(im, (int(round(iw * sc)), int(round(ih * sc))), interpolation=cv2.INTER_LANCZOS4)
    h2, w2 = im2.shape[:2]
    x = (w2 - w) // 2
    y = (h2 - h) // 2
    return im2[y:y + h, x:x + w]


for i in range(N):
    t = i / FPS
    # ---- 上区：真实页面在动（裁上半并按时间推进）----
    mi = MAIN_START + i
    mi = min(mi, len(mains) - 1)
    m = cv2.imread(mains[mi])
    # 只取卡片区（y 250..1010，避开 V4 原字幕），放进"窗口框"里缓慢上滚
    src = m[250:1010, :]
    fr_w = 1000
    sc = fr_w / src.shape[1]
    src = cv2.resize(src, (fr_w, int(round(src.shape[0] * sc))), interpolation=cv2.INTER_AREA)
    win_x0, win_y0, win_x1, win_y1 = 40, 120, 1040, 900
    win_w, win_h = win_x1 - win_x0, win_y1 - win_y0
    max_off = max(0, src.shape[0] - win_h)
    off = int(round(min(max_off, (i / max(1, N - 1)) * max_off)))
    top = np.full((TOP_H, W, 3), (13, 15, 20), np.uint8)
    cv2.rectangle(top, (win_x0, win_y0), (win_x1, win_y1), (22, 25, 31), -1)
    crop = src[off:off + win_h, :]
    top[win_y0:win_y0 + crop.shape[0], win_x0:win_x0 + crop.shape[1]] = crop

    # ---- 下区：主讲人 ----
    pi = i % len(press)
    p = cv2.imread(press[pi])
    ph = 930
    side = 46
    pw = W - side * 2
    person = cover(p, pw, ph)

    canvas = np.zeros((H, W, 3), np.uint8)
    canvas[0:TOP_H, :] = top
    # 下区底色取人像主色，避免黑边突兀
    bg = np.full((H - TOP_H, W, 3), (26, 28, 30), np.uint8)
    canvas[TOP_H:, :] = bg
    y0 = TOP_H + (H - TOP_H - ph) // 2
    canvas[y0:y0 + ph, side:side + pw] = person

    # 上下衔接：一条亮线 + 上区底部渐隐
    cv2.line(canvas, (0, TOP_H), (W, TOP_H), (72, 78, 86), 2)
    grad = np.linspace(0, 0.55, 90).reshape(-1, 1, 1)
    canvas[TOP_H - 90:TOP_H, :] = (canvas[TOP_H - 90:TOP_H, :].astype(np.float32) * (1 - grad)).astype(np.uint8)

    # ---- 字幕 ----
    img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    dr = ImageDraw.Draw(img)
    dr.text((46, 42), "真实页面 · 出厂记录", font=f_tag, fill=(150, 158, 170))
    dr.text((44, 78), "这个页面里装了什么", font=f_title, fill=(255, 255, 255))
    dr.rectangle([win_x0, win_y0, win_x1, win_y1], outline=(70, 78, 90), width=2)
    for t0, t1, text in SUBS:
        if t0 <= t < t1:
            bbox = dr.textbbox((0, 0), text, font=f_sub)
            tw = bbox[2] - bbox[0]
            x = (W - tw) // 2
            y = 1690
            for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
                dr.text((x + dx, y + dy), text, font=f_sub, fill=(0, 0, 0))
            dr.text((x, y), text, font=f_sub, fill=(255, 255, 255))
            break

    frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    cv2.imwrite(os.path.join(out_dir, f"{i:05d}.jpg"), frame, [int(cv2.IMWRITE_JPEG_QUALITY), 95])

print("done", len(glob.glob(os.path.join(out_dir, "*.jpg"))))






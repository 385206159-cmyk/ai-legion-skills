# -*- coding: utf-8 -*-
"""生成 A/B 对比片：上半=现行30fps(24fps最近邻重采样，19%重复帧)，下半=修复版(24fps原生+去闪+自适应锐度)"""
import os, glob, json
from PIL import Image, ImageDraw, ImageFont

BASE = r"F:\cc\products\_dsh_home\out\screen"
FONT_B = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_R = r"C:\Windows\Fonts\msyh.ttc"
W = 1080
PANEL_H = 940


def load_seq(d):
    fs = sorted(glob.glob(os.path.join(d, "*.jpg")) + glob.glob(os.path.join(d, "*.png")))
    return [Image.open(f).convert("RGB") for f in fs]


def crop_face(im, panel_h):
    """取人脸中景：正方形源图，裁上部 78% 再等比到panel尺寸"""
    w, h = im.size
    box = (int(w * 0.06), int(h * 0.04), int(w * 0.94), int(h * 0.04) + int(w * 0.88))
    c = im.crop(box)
    nh = panel_h
    nw = int(c.width * nh / c.height)
    c = c.resize((nw, nh), Image.LANCZOS)
    if nw > W:
        c = c.crop(((nw - W) // 2, 0, (nw - W) // 2 + W, nh))
    else:
        canvas = Image.new("RGB", (W, nh), (8, 8, 10))
        canvas.paste(c, ((W - nw) // 2, 0))
        c = canvas
    return c


def main():
    old = load_seq(os.path.join(BASE, "presenter_hd", "P1"))  # 78 帧 30fps 现状
    new = load_seq(os.path.join(BASE, "up_def1080"))        # 73 帧 24fps 修复
    n_out = 73
    outdir = os.path.join(BASE, "ab_frames")
    os.makedirs(outdir, exist_ok=True)
    for f in glob.glob(os.path.join(outdir, "*.jpg")):
        os.remove(f)

    fb = ImageFont.truetype(FONT_B, 46)
    fr = ImageFont.truetype(FONT_R, 30)
    for i in range(n_out):
        # 旧：72 帧在 30fps 下被拉到 ~102 帧；这里按同比例取整，保留原有"重复/跳帧"感
        oi = int(round(i * (len(old) - 1) / (n_out - 1)))
        top = crop_face(old[oi], PANEL_H)
        bot = crop_face(new[i], PANEL_H)
        canvas = Image.new("RGB", (W, PANEL_H * 2 + 12), (6, 7, 9))
        canvas.paste(top, (0, 0))
        canvas.paste(bot, (0, PANEL_H + 12))
        d = ImageDraw.Draw(canvas)
        d.rectangle([0, 0, 300, 62], fill=(150, 30, 30))
        d.text((22, 8), "旧：30fps 重采样", font=fb, fill=(255, 255, 255))
        d.rectangle([0, PANEL_H + 12, 300, PANEL_H + 74], fill=(24, 96, 60))
        d.text((22, PANEL_H + 20), "新：24fps 原生", font=fb, fill=(255, 255, 255))
        canvas.save(os.path.join(outdir, "%04d.jpg" % i), quality=93)
    json.dump({"frames": n_out, "fps": 24}, open(os.path.join(BASE, "ab_meta.json"), "w"))
    print("frames", n_out)


main()



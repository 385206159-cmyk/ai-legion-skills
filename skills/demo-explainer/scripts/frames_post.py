# -*- coding: utf-8 -*-
"""H3 出片后的帧后处理：超分混回 22% 原帧 + USM 锐化 + 细颗粒。

三步都做，缺一不可：
  1) 超分后必须混回原帧 22% 细节，否则皮肤发塑料（RealESRGAN 的锅）；
  2) USM 只补回锐度，过量会出白边（percent>110 明显发脏）；
  3) 加 2~3 的细颗粒，压掉"超分平滑"的人工感，人眼反而判定更真实。

用法（依次三步，目录对齐 f_0001.png 命名）：
  python frames_post.py blend  --raw work/<seg>_raw --up work/<seg>_up --out work/h3<seg>
  python frames_post.py sharp  --dir work/h3<seg>
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageFilter


def blend(raw, up, out, w_up=0.78):
    os.makedirs(out, exist_ok=True)
    n = 0
    for f in sorted(x for x in os.listdir(raw) if x.lower().endswith(".png")):
        a = Image.open(os.path.join(up, f)).convert("RGB")
        b = Image.open(os.path.join(raw, f)).convert("RGB").resize(a.size, Image.LANCZOS)
        Image.blend(b, a, w_up).save(os.path.join(out, f))
        n += 1
    print("blended", n, a.size)


def sharp(d, radius=2.4, percent=95, grain=2.6):
    rng = np.random.default_rng(7)
    n = 0
    for f in sorted(x for x in os.listdir(d) if x.lower().endswith(".png")):
        p = os.path.join(d, f)
        im = Image.open(p).convert("RGB")
        sh = im.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=3))
        im = Image.blend(im, sh, 0.85)
        a = np.asarray(im).astype(np.float32)
        a = np.clip(a + rng.normal(0, grain, a.shape[:2])[..., None], 0, 255).astype(np.uint8)
        Image.fromarray(a).save(p)
        n += 1
    print("sharpened", n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["blend", "sharp"])
    ap.add_argument("--raw")
    ap.add_argument("--up")
    ap.add_argument("--out")
    ap.add_argument("--dir")
    a = ap.parse_args()
    if a.mode == "blend":
        blend(a.raw, a.up, a.out)
    else:
        sharp(a.dir)


if __name__ == "__main__":
    main()

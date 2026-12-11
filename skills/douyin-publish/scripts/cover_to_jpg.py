# -*- coding: utf-8 -*-
"""封面 PNG -> 抖音可上传的 jpg（默认 quality 95，保持原比例）。

用法：
    python cover_to_jpg.py work2/cover_d1.png
    python cover_to_jpg.py work2/cover_d1.png -o work2/upload.jpg -q 92

为什么需要：抖音封面上传按 MIME 判定格式，CDP 注入的 png 会被判
「不支持的图片格式，只支持jpg, png, jpeg」；转成 jpg 后一次性通过。
"""
import argparse
import os
import sys

from PIL import Image


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("-o", "--out", default="")
    ap.add_argument("-q", "--quality", type=int, default=95)
    a = ap.parse_args()

    if not os.path.exists(a.src):
        print("missing:", a.src)
        return 1

    out = a.out or os.path.splitext(a.src)[0] + ".jpg"
    im = Image.open(a.src).convert("RGB")
    im.save(out, "JPEG", quality=a.quality, subsampling=0, optimize=True)
    w, h = im.size
    ratio_ok = abs(w / h - 0.75) < 0.01
    print(f"{out} {w}x{h} {os.path.getsize(out)}B 3:4={ratio_ok}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

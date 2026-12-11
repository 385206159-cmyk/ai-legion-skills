# -*- coding: utf-8 -*-
"""素材库索引：扫描 <lib>/<cat>/*.png，合成 index.json（含尺寸、锐度、来源、是否可作证据）。

为什么要有 index：素材一多就靠标签找，不靠翻目录。evidence 字段决定它能不能上"我实测"的画面。

用法：
  python libindex.py --lib <library目录>
"""
import argparse
import json
import os

import numpy as np
from PIL import Image


def sharpness(im):
    a = np.asarray(im.convert("L")).astype(np.float32)
    k = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], np.float32)
    h, w = a.shape
    out = np.zeros_like(a)
    c = a[1:h - 1, 1:w - 1] * -4
    c += a[:-2, 1:w - 1] + a[2:, 1:w - 1] + a[1:h - 1, :-2] + a[1:h - 1, 2:]
    out[1:h - 1, 1:w - 1] = c
    return round(float(out.var()), 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lib", required=True)
    a = ap.parse_args()
    with open(os.path.join(a.lib, "manifest.json"), encoding="utf-8") as f:
        items = json.load(f)["items"]
    meta = {i["id"]: i for i in items}

    idx = []
    for cat in sorted(os.listdir(a.lib)):
        d = os.path.join(a.lib, cat)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.lower().endswith((".png", ".jpg", ".jpeg", ".mp4")):
                continue
            iid = os.path.splitext(fn)[0]
            # DAM 命名：<cat>-<nn>，别的格式一律提醒，否则素材一多就找不回
            if not iid.startswith(cat + "-"):
                print("WARN 命名不合规（应为 %s-NN）：%s" % (cat, fn), flush=True)
            p = os.path.join(d, fn)
            m = meta.get(iid, {})
            rec = {"id": iid, "cat": cat, "path": p,
                   "kind": m.get("kind", "rephoto"),
                   "tags": m.get("tags", []),
                   "ltags": m.get("ltags", []),
                   "evidence": m.get("kind", "rephoto") == "rephoto",
                   "uses": m.get("uses", []),
                   "bytes": os.path.getsize(p)}
            if fn.lower().endswith((".png", ".jpg", ".jpeg")):
                im = Image.open(p)
                rec["w"], rec["h"] = im.size
                rec["sharp"] = sharpness(im)
                rec["bright"] = round(float(np.asarray(im.convert("L")).mean()), 1)
            idx.append(rec)

    got = {r["id"] for r in idx}
    missing = [i["id"] for i in items if i["id"] not in got]
    out = os.path.join(a.lib, "index.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"count": len(idx), "missing": missing, "items": idx}, f,
                  ensure_ascii=False, indent=2)
    bycat = {}
    for r in idx:
        bycat[r["cat"]] = bycat.get(r["cat"], 0) + 1
    print("SAVED", out, "count", len(idx), bycat, "missing", len(missing))
    if missing:
        print("缺图：", ",".join(missing), flush=True)


if __name__ == "__main__":
    main()

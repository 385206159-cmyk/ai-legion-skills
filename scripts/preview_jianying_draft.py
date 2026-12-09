# -*- coding: utf-8 -*-
"""按剪映草稿 json 的实际 transform 复现一帧，肉眼核对版式"""
import json, os
import numpy as np
import cv2
from PIL import Image

S = r"F:\cc\products\_dsh_home\out\screen"
ROOT = r"C:\Users\李宜晋\AppData\Local\JianyingPro\User Data\Projects\com.lveditor.draft\V9_博主结构_编排demo"
W, H = 1080, 1920

d = json.load(open(os.path.join(ROOT, "draft_content.json"), encoding="utf-8"))
canvas = np.full((H, W, 3), (12, 14, 18), np.uint8)

vtracks = [t for t in d["tracks"] if t["type"] == "video"]
# 轨道顺序：先主画面后主讲人（绘制顺序按轨道列表）
for ti, t in enumerate(vtracks):
    for seg in t["segments"]:
        mat = [m for m in d["materials"]["videos"] if m["id"] == seg["material_id"]][0]
        path = mat["path"]
        cs = seg.get("clip", {}).get("transform", {})
        sx, sy = cs.get("scale", {}).get("x", 1.0) if isinstance(cs.get("scale"), dict) else 1.0, 1.0
        tx, ty = cs.get("x", 0.0), cs.get("y", 0.0)
        # 帧号取第 30 帧
        cap = cv2.VideoCapture(path)
        cap.set(cv2.CAP_PROP_POS_FRAMES, 30)
        ok, frame = cap.read()
        cap.release()
        if not ok:
            continue
        fh, fw = frame.shape[:2]
        nw, nh = int(fw * sx), int(fh * sy)
        frame = cv2.resize(frame, (nw, nh), interpolation=cv2.INTER_AREA)
        cx = int(W / 2 + tx * (W / 2))
        cy = int(H / 2 + ty * (H / 2))
        x0, y0 = cx - nw // 2, cy - nh // 2
        xs, ys = max(0, x0), max(0, y0)
        xe, ye = min(W, x0 + nw), min(H, y0 + nh)
        canvas[ys:ye, xs:xe] = frame[ys - y0:ye - y0, xs - x0:xe - x0]
        print("track", ti, os.path.basename(path), "->", (x0, y0, nw, nh))

img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
img.save(os.path.join(S, "_v7_check", "draft_preview.jpg"), quality=92)
print("preview saved")


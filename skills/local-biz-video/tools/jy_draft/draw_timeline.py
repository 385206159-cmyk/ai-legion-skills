# -*- coding: utf-8 -*-
"""把生成的剪映草稿画成时间线示意图"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expandvars(r"%LOCALAPPDATA%\JianyingPro\User Data\Projects\com.lveditor.draft")
NAME = "AI剪辑-建材结构-可编辑"
j = json.load(open(os.path.join(ROOT, NAME, "draft_content.json"), "r", encoding="utf-8"))

W, H = 1760, 940
BG = (17, 19, 26)
img = Image.new("RGB", (W, H), BG)
dr = ImageDraw.Draw(img)
FB = r"C:\Windows\Fonts\msyhbd.ttc"
FR = r"C:\Windows\Fonts\msyh.ttc"
f_t  = ImageFont.truetype(FB, 30)
f_s  = ImageFont.truetype(FR, 19)
f_l  = ImageFont.truetype(FR, 17)
f_x  = ImageFont.truetype(FR, 15)

dr.text((48, 34), "剪映工程时间线（AI 直接生成，可编辑）", font=f_t, fill=(255, 255, 255))
dr.text((48, 78), "AI剪辑-建材结构-可编辑   1080×1920 · 30fps · 23.2s · 8画面 / 8配音 / 7字幕",
        font=f_s, fill=(150, 158, 175))

# 时间刻度
X0, X1 = 300, 1690
TOTAL = j["duration"] / 1e6
YL = 470
dr.line((X0, YL, X1, YL), fill=(70, 76, 92), width=2)
for s in range(0, int(TOTAL) + 1, 4):
    x = X0 + (X1 - X0) * s / TOTAL
    dr.line((x, YL, x, YL + 8), fill=(70, 76, 92))
    dr.text((x - 10, YL + 12), f"{s}s", font=f_x, fill=(120, 128, 145))

colors = {"video": (64, 158, 255), "audio": (46, 204, 113), "text": (255, 176, 60)}
names  = {"video": "主画面", "audio": "配音", "text": "字幕"}
rows   = {"video": 170, "audio": 305, "text": 400}
RH     = 68

mats = j["materials"]
def vname(seg):
    try:
        mid = seg["material_id"]
        for v in mats["videos"] + mats.get("images", []):
            if v["id"] == mid:
                p = v.get("path", "")
                return os.path.basename(p)
    except Exception:
        pass
    return "clip"

def aname(seg):
    try:
        mid = seg["material_id"]
        for a in mats["audios"]:
            if a["id"] == mid:
                return os.path.basename(a.get("path", ""))
    except Exception:
        pass
    return "audio"

def tname(seg):
    try:
        mid = seg["material_id"]
        for t in mats["texts"]:
            if t["id"] == mid:
                raw = t.get("content", "")
                try:
                    c = json.loads(raw)
                    return c.get("text", "").replace("\n", " / ")
                except Exception:
                    return str(raw).replace("\n", " / ")
    except Exception:
        pass
    return "text"

def fit(txt, font, maxw):
    if dr.textlength(txt, font=font) <= maxw:
        return txt
    while txt and dr.textlength(txt + "…", font=font) > maxw:
        txt = txt[:-1]
    return txt + "…"

for tr in j["tracks"]:
    ty = tr["type"]
    if ty not in rows:
        continue
    y = rows[ty]
    dr.text((48, y + 20), names[ty], font=f_s, fill=colors[ty])
    dr.rounded_rectangle((48, y, 108, y + 6), 3, fill=colors[ty])
    for seg in tr["segments"]:
        st = seg["target_timerange"]["start"] / 1e6
        du = seg["target_timerange"]["duration"] / 1e6
        x = X0 + (X1 - X0) * st / TOTAL
        w = max((X1 - X0) * du / TOTAL, 3)
        dr.rounded_rectangle((x, y, x + w, y + RH), 6, fill=colors[ty], outline=(255,255,255,60))
        label = {"video": vname, "audio": aname, "text": tname}[ty](seg)
        dark = (10, 14, 20)
        if label and len(label) > 1:
            lf = f_x if ty == "text" else f_l
            dr.text((x + 8, y + 10), fit(label, lf, w - 16), font=lf, fill=dark)
            dr.text((x + 8, y + 34), f"{du:.1f}s", font=f_x, fill=dark)

dr.text((48, 640), "为什么要这个：交付给客户的不是一个改不动的 mp4，而是一条他能自己改字、换图、调时长的工程。", font=f_s, fill=(230, 234, 242))
dr.text((48, 686), "字幕是独立文字层 —— 改价格、改活动、改电话，在剪映里两分钟，不用重做整条片。", font=f_s, fill=(150, 158, 175))
dr.text((48, 760), "来源：pyJianYingDraft 0.3.1（Apache-2.0，★4616）→ 直接写 draft_content.json，不模拟鼠标、不点界面。", font=f_l, fill=(120, 128, 145))
dr.text((48, 792), "校验：与已知可打开的工程（爆款复刻-接口自测）逐字段比对，28/28 顶层字段一致，version 360000 / new_version 110.0.0。", font=f_l, fill=(120, 128, 145))
dr.text((48, 824), "限制：剪映 6+ 加密只影响「读别人的模板」；生成新草稿不受影响。导出成片仍需在剪映里按一次导出。", font=f_l, fill=(255, 140, 120))

out = r"F:\tmp\mt\ind\jy\timeline_jy.png"
img.save(out, quality=95)
print("SAVED", out)

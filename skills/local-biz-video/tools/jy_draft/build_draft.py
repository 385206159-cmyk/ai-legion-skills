# -*- coding: utf-8 -*-
"""用 pyJianYingDraft 直接生成剪映草稿：画面/配音/字幕分轨，全部可编辑。"""
import os, sys, json
import pyJianYingDraft as d

DRAFT_ROOT = os.path.expandvars(r"%LOCALAPPDATA%\JianyingPro\User Data\Projects\com.lveditor.draft")
NAME = "AI剪辑-建材结构-可编辑"
P = r"F:\tmp\mt\ind\ind\jc"
MAT = os.path.join(P, "mat")
H3 = r"F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\output\ind\jc_00001_.mp4"

# (视频/图片, 时长秒, 字幕, 配音)
SHOTS = [
    (H3,                    2.60, None,                              "vo.wav"),
    (os.path.join(MAT,"hero_b.png"),  3.10, "780一平\n含板 含装 含五金", "vo_q1.wav"),
    (os.path.join(MAT,"bad_c1.png"),  2.80, "外面报价1200起\n一平省420",  "vo_q2.wav"),
    (os.path.join(MAT,"ply_0.png"),   3.00, "实木多层板\n不是颗粒板",      "vo_q3.wav"),
    (os.path.join(MAT,"wh_0.png"),    2.90, "板都在仓里\n你自己来挑",      "vo_q4.wav"),
    (os.path.join(MAT,"proc_01.png"), 3.00, "我自己上手压\n一道都不省",    "vo_p8.wav"),
    (os.path.join(MAT,"proc_02.png"), 2.80, "到货每块\n我都得验",          "vo_p3.wav"),
    (os.path.join(MAT,"cust_01.png"), 3.00, "本月只接8家\n还剩3个位",      "vo_q5.wav"),
]

folder = d.DraftFolder(DRAFT_ROOT)
script = folder.create_draft(NAME, 1080, 1920, fps=30, allow_replace=True)

vtrack = script.append_track(d.TrackSpec(d.TrackType.video, "主画面"))
atrack = script.append_track(d.TrackSpec(d.TrackType.audio, "配音"))
ttrack = script.append_track(d.TrackSpec(d.TrackType.text,  "字幕"))

FONT = getattr(d.FontType, "抖音美好体")
cur = 0
for src, dur, cap, vo in SHOTS:
    us = int(dur * d.SEC)
    # 主画面：压满竖屏
    cs = d.ClipSettings(scale_x=1.0, scale_y=1.0, transform_x=0.0, transform_y=0.0)
    script.add_segment(d.VideoSegment(src, d.Timerange(cur, us), clip_settings=cs), vtrack)
    # 配音：与所在镜头起点对齐
    vp = os.path.join(P, vo)
    if os.path.exists(vp):
        am = d.AudioMaterial(vp)
        adur = min(us, int(am.duration))
        script.add_segment(d.AudioSegment(am, d.Timerange(cur, adur), volume=1.0), atrack)
    # 字幕：独立文字轨，可整条改字
    if cap:
        script.add_segment(
            d.TextSegment(
                cap,
                d.Timerange(cur + int(0.10 * d.SEC), us - int(0.20 * d.SEC)),
                font=FONT,
                style=d.TextStyle(size=14.0, bold=True, color=(1.0, 1.0, 1.0), align=1, auto_wrapping=True),
                clip_settings=d.ClipSettings(transform_y=0.42),
            ),
            ttrack,
        )
    cur += us

script.save()
total = cur / d.SEC
print("DRAFT_OK", NAME, "total=%.2fs" % total)

# 回读校验
c = os.path.join(DRAFT_ROOT, NAME, "draft_content.json")
j = json.load(open(c, "r", encoding="utf-8"))
print("version", j.get("version"), "new_version", j.get("new_version"), "duration_us", j.get("duration"))
print("canvas", j["canvas_config"]["width"], "x", j["canvas_config"]["height"])
for t in j["tracks"]:
    print("track", t["type"], "segments", len(t["segments"]))

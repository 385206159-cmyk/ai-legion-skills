# -*- coding: utf-8 -*-
"""用 pyJianYingDraft 把分层素材排成剪映草稿（编排层落地验证）"""
import pyJianYingDraft as d
from pyJianYingDraft import ClipSettings, TextStyle, TextSegment, trange_seconds, TrackSpec, TrackType

S = r"F:\cc\products\_dsh_home\out\screen"
DRAFT_ROOT = r"C:\Users\李宜晋\AppData\Local\JianyingPro\User Data\Projects\com.lveditor.draft"
NAME = "V9_博主结构_编排demo"

folder = d.DraftFolder(DRAFT_ROOT)
script = folder.create_draft(NAME, 1080, 1920, 24, allow_replace=True)

main, person, sub, vo = script.append_tracks([
    TrackSpec(TrackType.video, "主画面"),
    TrackSpec(TrackType.video, "主讲人"),
    TrackSpec(TrackType.text, "字幕"),
    TrackSpec(TrackType.audio, "配音"),
])
print("tracks ok")

# 主画面 968x770，中心 y=617（画布上半）
script.add_segment(d.VideoSegment(
    S + r"\A_page.mp4", trange_seconds(0, duration=6.208),
    clip_settings=ClipSettings(transform_y=-0.443)), main)

# 主讲人 420x420 右下，twelve 两段接续
for start, dur in ((0, 3.042), (3.042, 3.042)):
    script.add_segment(d.VideoSegment(
        S + r"\B_person.mp4", trange_seconds(start, duration=dur),
        clip_settings=ClipSettings(transform_x=0.507, transform_y=0.723)), person)
print("video ok")

style = TextStyle(size=5.2, bold=True, align=1)
script.add_segment(TextSegment("这条视频不讲价格。", trange_seconds(0.05, duration=2.65), style=style,
                               clip_settings=ClipSettings(transform_y=0.042)), sub)
script.add_segment(TextSegment("讲一个页面里到底装了什么。", trange_seconds(3.05, duration=3.00), style=style,
                               clip_settings=ClipSettings(transform_y=0.042)), sub)

script.add_segment(d.AudioSegment(S + r"\blogger_vo.wav", trange_seconds(0, duration=6.138), volume=1.0), vo)
print("text+audio ok")

script.save()
print("SAVED", NAME)
print("has_draft", folder.has_draft(NAME))
print([x for x in folder.list_drafts() if "V9" in x])



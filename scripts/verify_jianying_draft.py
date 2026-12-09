# -*- coding: utf-8 -*-
import json, os

ROOT = r"C:\Users\李宜晋\AppData\Local\JianyingPro\User Data\Projects\com.lveditor.draft\V9_博主结构_编排demo"
print("files:", sorted(os.listdir(ROOT))[:8])
p = os.path.join(ROOT, "draft_content.json")
d = json.load(open(p, encoding="utf-8"))
print("canvas:", d["canvas_config"])
tr = d["tracks"]
print("tracks:", len(tr))
for t in tr:
    print("  ", t["type"], "segments=", len(t.get("segments", []))
          , "dur=", t.get("segments", [{}])[-1].get("target_timerange", {}).get("duration") if t.get("segments") else 0)
mats = d["materials"]
for k in ("videos", "audios", "texts"):
    print(k, len(mats.get(k, [])))


def us(v):
    return v / 1e6


segs = [s for t in tr for s in t.get("segments", [])]
tot = max((s["target_timerange"]["start"] + s["target_timerange"]["duration"]) for s in segs)
print("timeline_end_s:", us(tot), "segments_total:", len(segs))

# -*- utf-8 -*-
"""pack_ingest.py —— 把行业包采集结果入线索库，并按行业包口径判级。

用法：python pack_ingest.py <pack_id> [--task]
读   ：F:\\cc\\products\\_dsh_home\\out\\pack_<id>.json（collect_pack.js 产出）
写   ：legion.db 的 c_videos / c_comments / c_leads；c_leads.biz_line=<pack_id>
为什么单独写：huoke_core.add_comments 默认用建站词表打分，家居评论会被判成 C；
              这里把行业包的三级词表显式传进去（words=(strong, medium, exclude)）。
"""
import json
import os
import re
import sqlite3
import sys

LEGION = r"F:\cc\products\_dsh_home\legion"
OUT = r"F:\cc\products\_dsh_home\out"
sys.path.insert(0, LEGION)

import huoke_core  # noqa: E402

DB = huoke_core.DB


def load_pack(pid):
    f = os.path.join(LEGION, "industry_packs", pid + ".json")
    with open(f, encoding="utf-8") as fh:
        return json.load(fh)


def main():
    pid = sys.argv[1] if len(sys.argv) > 1 else "jiaju"
    pack = load_pack(pid)
    src = os.path.join(OUT, "pack_%s.json" % pid)
    if not os.path.exists(src):
        print("MISS", src)
        return 2
    data = json.load(open(src, encoding="utf-8"))

    words = (pack.get("intent_strong") or [], pack.get("intent_medium") or [], pack.get("intent_exclude") or [])
    # speaker_noise：昵称即同行/卖课/资料号，评论一律不入库（与 collect_pack.js 双保险）
    _snp = pack.get("speaker_noise") or ""
    snp_re = re.compile(_snp) if _snp else None
    dropped = 0
    if snp_re:
        for item in data.get("videos") or []:
            kept = [h for h in (item.get("hits") or []) if not snp_re.search(h.get("nickname") or "")]
            dropped += len(item.get("hits") or []) - len(kept)
            item["hits"] = kept
    huoke_core.init()

    if "--dry" in sys.argv:
        n = 0
        for item in data.get("videos") or []:
            for h in item["hits"]:
                tier, hs = huoke_core.score(h["text"], words=words)
                n += 1
                print("DRY %-14s %-4s %s" % (h["nickname"][:12], tier or '-', h["text"][:56]))
        print("DRY total=%d pack=%s（未写库）" % (n, pid))
        return 0

    task_id = None
    if "--task" in sys.argv:
        r = huoke_core.new_task("harvest", "行业包·%s·%s" % (pack.get("id"), pack.get("name")),
                                {"pack": pid, "keywords": pack.get("keywords")}, total=len(pack.get("keywords") or []))
        task_id = (r or {}).get("task_id")

    tot = {"new": 0, "a": 0, "b": 0, "skipped": 0, "videos": 0}
    for item in data.get("videos") or []:
        res = huoke_core.add_comments(item["video"], item["hits"], words=words,
                                     project=pack.get("name") or "", keyword=item.get("keyword") or "",
                                     biz_line=pid)
        tot["videos"] += 1
        for k in ("new", "a", "b", "skipped"):
            tot[k] += int((res or {}).get(k) or 0)
        print("video %s comments=%d -> %s" % (item["video"]["native_id"], len(item["hits"]),
                                              json.dumps(res, ensure_ascii=False)))

    # 给本次线索打行业标签
    vids = ["douyin:%s" % i["video"]["native_id"] for i in (data.get("videos") or [])]
    tagged = 0
    if vids:
        c = sqlite3.connect(DB)
        try:
            cur = c.cursor()
            for vid in vids:
                cur.execute("UPDATE c_leads SET biz_line=? WHERE video_id=?", (pid, vid))
                tagged += cur.rowcount
            c.commit()
        finally:
            c.close()

    if task_id:
        huoke_core.task_finish(task_id, "完成",
                               "videos=%d new=%d A=%d B=%d" % (tot["videos"], tot["new"], tot["a"], tot["b"]))

    print("TOTAL", json.dumps(tot, ensure_ascii=False), "tagged=%d" % tagged,
          "dropped_speaker=%d" % dropped, "pack=%s" % pid)
    return 0


if __name__ == "__main__":
    sys.exit(main())

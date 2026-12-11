# -*- coding: utf-8 -*-
"""素材库检索：按标签/分类/是否可作证据筛，输出可直接粘进脚本的路径。

用法：
  python libsearch.py --lib <library目录> --tags 显卡
  python libsearch.py --lib <library目录> --cat rack --evidence
  python libsearch.py --lib <library目录> --tags 机房 --limit 3 --json
  python libsearch.py --lib <library目录> --ltag rack        # 层级标签，父级命中全部子级
"""
import argparse
import json
import os


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lib", required=True)
    ap.add_argument("--tags", default="")
    ap.add_argument("--cat", default="")
    ap.add_argument("--ltag", default="", help="层级标签前缀，如 rack 命中 rack/cable；多值逗号分隔")
    ap.add_argument("--evidence", action="store_true", help="只要可作证据的（实拍/录屏）")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    with open(os.path.join(a.lib, "index.json"), encoding="utf-8") as f:
        items = json.load(f)["items"]
    tags = [t.strip() for t in a.tags.split(",") if t.strip()]
    ltags = [t.strip() for t in a.ltag.split(",") if t.strip()]

    hits = []
    for r in items:
        if a.cat and r["cat"] != a.cat:
            continue
        if a.evidence and not r.get("evidence"):
            continue
        if tags and not all(any(t in x for x in r.get("tags", [])) for t in tags):
            continue
        if ltags and not all(any(x == t or x.startswith(t + "/") for x in r.get("ltags", [])) for t in ltags):
            continue
        hits.append(r)
    hits.sort(key=lambda r: -r.get("sharp", 0))
    hits = hits[:a.limit]

    if a.json:
        print(json.dumps(hits, ensure_ascii=False, indent=2))
    else:
        for r in hits:
            print("%-10s %-7s %-9s %sx%s sharp=%-7s %s" %
                  (r["id"], r["cat"], "证据" if r.get("evidence") else "氛围",
                   r.get("w", "-"), r.get("h", "-"), r.get("sharp", "-"), r["path"]))
        print("共 %d 条" % len(hits))


if __name__ == "__main__":
    main()

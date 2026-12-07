#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""pick_shots.py — 检索镜头卡，输出候选表或分镜草稿。

用法：
  python pick_shots.py                        # 列出全部 124 张卡的分类概览
  python pick_shots.py --cat opening          # 只看某类
  python pick_shots.py --q 字 --tag typography
  python pick_shots.py --plan 15 --out storyboard.json
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "references" / "shots"


def parse_card(p: Path):
    txt = p.read_text(encoding="utf-8", errors="ignore")
    m = re.match(r"^---\s*\n(.*?)\n---", txt, re.S)
    fm = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line and not line.strip().startswith("#"):
                k, v = line.split(":", 1)
                fm[k.strip()] = v.strip()
    # 时长里的帧数，取第一个数字
    dur = fm.get("时长", "")
    d = re.search(r"(\d+)\s*f", dur)
    frames = int(d.group(1)) if d else 0
    return {
        "name": fm.get("name") or p.stem,
        "cat": p.parent.name,
        "brief": fm.get("一句话", ""),
        "use": fm.get("适用", ""),
        "dur": dur,
        "frames": frames,
        "energy": fm.get("能量", ""),
        "tags": fm.get("标签", ""),
        "path": str(p.relative_to(ROOT)),
    }


def load():
    out = []
    if not SHOTS.exists():
        sys.exit("找不到 %s" % SHOTS)
    for p in sorted(SHOTS.rglob("*.md")):
        if p.name.startswith("ATTRIBUTION"):
            continue
        out.append(parse_card(p))
    return out


def score(c, q):
    if not q:
        return 1
    s = 0
    low = q.lower()
    for w in low.split():
        if w in c["name"].lower(): s += 3
        if w in c["brief"].lower(): s += 3
        if w in c["use"].lower(): s += 2
        if w in c["tags"].lower(): s += 2
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cat")
    ap.add_argument("--q", default="")
    ap.add_argument("--tag", default="")
    ap.add_argument("--energy", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--plan", type=float, default=0, help="目标总秒数，输出分镜草稿")
    ap.add_argument("--fps", type=float, default=24)
    ap.add_argument("--out", default="")
    a = ap.parse_args()

    cards = load()
    if a.cat:
        cards = [c for c in cards if c["cat"] == a.cat]
    if a.tag:
        cards = [c for c in cards if a.tag in c["tags"]]
    if a.energy:
        cards = [c for c in cards if a.energy in c["energy"]]
    if a.q:
        cards = [c for c in cards if score(c, a.q) > 0]
        cards.sort(key=lambda c: -score(c, a.q))
    if a.limit:
        cards = cards[: a.limit]

    if not a.q and not a.cat:
        from collections import Counter
        cnt = Counter(c["cat"] for c in cards)
        print("共 %d 张卡" % len(cards))
        for k, v in sorted(cnt.items()):
            print("  %-14s %3d" % (k, v))
        print("\n加 --cat / --q / --tag 继续筛；--plan 15 出分镜草稿。")
        return

    for c in cards:
        print("[%s] %-28s %-6s %s" % (c["cat"], c["name"], c["frames"] or "-", c["brief"][:70]))

    if a.plan > 0:
        total_f = int(a.plan * a.fps)
        bid = a.out or "storyboard.json"
        board = {
            "fps": a.fps,
            "target_frames": total_f,
            "candidates": [
                {"name": c["name"], "cat": c["cat"], "frames": c["frames"],
                 "energy": c["energy"], "brief": c["brief"][:90], "path": c["path"]}
                for c in cards
            ],
            "shots": [],
        }
        Path(bid).write_text(json.dumps(board, ensure_ascii=False, indent=2), encoding="utf-8")
        print("\n候选已写入 %s（%d 条）。下一步：把 holes 填成 shots[]，再交给 local_assemble.py。" % (bid, len(cards)))


if __name__ == "__main__":
    main()

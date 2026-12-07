#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
legion-git-learning :: 采集器
只做一件事：把 git 历史整理成"可判定的证据"，不生产结论。
结论由 agent 读 candidates.json 后写进 LEARNINGS.md（每条必须带 commit 出处）。

用法：
    python learn.py                 # 采集自上次水位以来的新提交
    python learn.py --all           # 全量重采（调试用）
    python learn.py --since 2026-12-01
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_ROOT = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(SKILL_ROOT, "..", ".."))
# Windows 下 python 子进程常拿不到 PATH 里的 git，写死候选路径
GIT = None
for _c in (r"C:\Program Files\Git\cmd\git.exe", r"C:\Program Files\Git\bin\git.exe", "git"):
    if _c == "git" or os.path.exists(_c):
        GIT = _c
        break
LEARNINGS = os.path.join(SKILL_ROOT, "LEARNINGS.md")
# 水位随仓库走（不进 _work，_work 被 .gitignore 忽略，换台机器会丢）
WATERMARK = os.path.join(SKILL_ROOT, "_watermark.txt")
LEGACY_WATERMARK = os.path.join(SKILL_ROOT, "_work", "watermark.txt")
OUT_DIR = os.path.join(SKILL_ROOT, "_work")
OUT = os.path.join(OUT_DIR, "candidates.json")

# 只认这些前缀/关键词的提交是"经验源"；其余（docs、chore）跳过
VALUABLE = re.compile(
    r"(fix|rule|feat|opt|perf|h3|viral|prompt|audio|mix|sub|字幕|配音|口播|打分|门禁|坑|参数|阈值|配方)",
    re.I,
)


def run(args):
    p = subprocess.run([GIT] + args, cwd=REPO, capture_output=True, text=True, encoding="utf-8")
    if p.returncode != 0:
        sys.stderr.write("git 失败: %s\n%s\n" % (" ".join(args), p.stderr[:500]))
        return ""
    return p.stdout.strip()


def read_seen():
    """已收录的 commit 集合：从 LEARNINGS.md 里抓 8~40 位 hex。"""
    if not os.path.exists(LEARNINGS):
        return set()
    txt = open(LEARNINGS, encoding="utf-8").read()
    return set(re.findall(r"\b[0-9a-f]{7,40}\b", txt))


def read_watermark():
    for p in (WATERMARK, LEGACY_WATERMARK):
        if os.path.exists(p):
            t = open(p, encoding="utf-8").read().strip()
            if t:
                return t
    return None


def files_of(sha):
    out = run(["show", "--name-only", "--pretty=format:", sha])
    return [l.strip() for l in out.splitlines() if l.strip()][:12]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--since", default=None)
    ap.add_argument("--limit", type=int, default=40, help="单次最多整理多少条提交")
    a = ap.parse_args()

    os.makedirs(OUT_DIR, exist_ok=True)

    fmt = "%H%x1f%ad%x1f%an%x1f%s"
    args = ["log", "--all", "--date=short", "--pretty=format:" + fmt]
    if a.since:
        args.append("--since=" + a.since)
    raw = run(args)

    commits = []
    for line in raw.splitlines():
        parts = line.split("\x1f")
        if len(parts) < 4:
            continue
        commits.append({"sha": parts[0], "date": parts[1], "author": parts[2], "subject": parts[3]})

    # 水位用 commit sha：只取水位之上（更新）的提交。找不到水位=首次/被 rebase，按全量处理。
    wm = None if (a.all or a.since) else read_watermark()
    if wm:
        idx = None
        for i, c in enumerate(commits):
            if c["sha"].startswith(wm) or wm.startswith(c["sha"][:12]):
                idx = i
                break
        commits = commits[:idx] if idx is not None else commits

    seen = read_seen()
    fresh = [c for c in commits if c["sha"][:7] not in seen and c["sha"] not in seen]

    picked, skipped = [], []
    for c in fresh:
        if len(picked) >= a.limit:
            skipped.append({"sha": c["sha"][:7], "why": "超出单次配额，留到下次"})
            continue
        if not VALUABLE.search(c["subject"]):
            skipped.append({"sha": c["sha"][:7], "why": "非经验类提交（docs/chore/同步）"})
            continue
        body = run(["show", "-s", "--pretty=format:%b", c["sha"]])
        c["body"] = (body or "").strip()[:600]
        c["files"] = files_of(c["sha"])
        picked.append(c)

    payload = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "repo": REPO,
        "total_commits": len(commits),
        "new_commits": len(fresh),
        "picked": picked,
        "skipped": skipped,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print("repo      = %s" % REPO)
    print("commits   = %d（全量），新增未收录 = %d" % (len(commits), len(fresh)))
    print("picked    = %d，skipped = %d" % (len(picked), len(skipped)))
    for c in picked:
        print("  %s %s <%s> %s" % (c["sha"][:7], c["date"], c["author"], c["subject"][:60]))
    print("out       = %s" % OUT)


if __name__ == "__main__":
    main()

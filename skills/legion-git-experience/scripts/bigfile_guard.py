#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
体积护栏：把"大文件不进库"这条军规做成可执行检查。

两种用法：
1) 审计（看仓库历史里已经有多少大对象，找罪魁）
     python bigfile_guard.py --repo F:\\cc\\products\\ai-legion --repo F:\\cc\\products\\ai-legion-skills --mb 20
2) 装钩子（以后 commit 超过阈值直接拦下）
     python bigfile_guard.py --install F:\\cc\\products\\ai-legion --mb 20

钩子逻辑：暂存区里任一文件 > 阈值即拒绝提交，并提示走 CDN/外链或不入库。
"""
import argparse
import os
import subprocess
import sys


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def audit(repo, mb):
    limit = int(mb * 1048576)
    rev = git(repo, "rev-list", "--objects", "--all")
    if rev.returncode != 0:
        print(f"[skip] {repo}: {rev.stderr.strip()[:100]}")
        return []
    # 必须把对象清单喂给 stdin；不给 stdin 会挂住（第一次实测就这样卡了 4 分钟）
    chk = subprocess.run(["git", "-C", repo, "cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)"],
                         input=rev.stdout, capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    sizes, paths = {}, {}
    for line in chk.stdout.splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[1] == "blob":
            sizes[parts[0]] = int(parts[2])
    for line in rev.stdout.splitlines():
        sha, _, p = line.partition(" ")
        paths[sha] = p
    big = [(paths.get(s, "?"), sz) for s, sz in sizes.items() if sz > limit]
    big.sort(key=lambda x: -x[1])
    print(f"\n=== {os.path.basename(repo)} · 历史 blob > {mb}MB：{len(big)} 个 ===")
    for p, sz in big[:15]:
        print(f"  {sz/1048576.0:8.1f}MB  {p}")
    if len(big) > 15:
        print(f"  …另有 {len(big)-15} 个")
    return big


HOOK = r"""#!/bin/sh
# 体积护栏（由 legion-git-experience/bigfile_guard.py 安装）
LIMIT_MB=__LIMIT__
LIMIT=$((LIMIT_MB * 1048576))
fail=0
for f in $(git diff --cached --name-only --diff-filter=ACM); do
  [ -f "$f" ] || continue
  sz=$(wc -c < "$f" | tr -d ' ')
  if [ "$sz" -gt "$LIMIT" ]; then
    echo "[大文件拦截] $f 约 $((sz/1048576))MB > ${LIMIT_MB}MB"
    echo "  走 CDN/外链，或加进 .gitignore；不要原生入库。"
    fail=1
  fi
done
exit $fail
"""


def install(repo, mb):
    hooks = os.path.join(repo, ".git", "hooks")
    os.makedirs(hooks, exist_ok=True)
    dst = os.path.join(hooks, "pre-commit")
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(HOOK.replace("__LIMIT__", str(int(mb))))
    try:
        os.chmod(dst, 0o755)
    except Exception:
        pass
    print(f"已安装 pre-commit 钩子：{dst}（阈值 {mb}MB）")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", action="append", default=[])
    ap.add_argument("--install", action="append", default=[])
    ap.add_argument("--mb", type=float, default=20)
    args = ap.parse_args()
    if not args.repo and not args.install:
        ap.print_help()
        return 2
    for r in args.repo:
        audit(r, args.mb)
    for r in args.install:
        install(r, args.mb)
    return 0


if __name__ == "__main__":
    sys.exit(main())

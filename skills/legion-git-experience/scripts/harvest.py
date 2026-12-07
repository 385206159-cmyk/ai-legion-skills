#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
从军团成员的 git 提交记录里抽"经验"-> 归纳成可执行军规 -> 回写每个成员的反馈。

用法：
  python harvest.py                # 增量：只处理上次没处理过的提交
  python harvest.py --full        # 全量重扫（状态与规则库重建）
  python harvest.py --days 30     # 只看最近 N 天
  python harvest.py --dry         # 只打印不写

产出（在 ai-legion 仓库 legion/team/feedback/，可直接 commit 给全军团看）：
  RULES.md          军规排行（覆盖生成，高频在前，带命中成员与来源）
  LESSONS.md        批次流水（只追加，每批写新规则与升频规则）
  <成员>.md          给每个成员的反馈（覆盖，只留他确实撞过的）
  README.md         索引
  _state.json       已处理提交；_rules_index.json 规则计数；_feedback.json 本批明细
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime

DEFAULT_REPOS = [
    ("ai-legion", r"F:\cc\products\ai-legion"),
    ("ai-legion-skills", r"F:\cc\products\ai-legion-skills"),
]
LEGION_ROOT = os.environ.get("AI_LEGION_ROOT", r"F:\cc\products\ai-legion")
OUT_ROOT = os.path.join(LEGION_ROOT, "legion", "team", "feedback")

MEMBER_ALIASES = {
    "军团2": "军团2", "军团3": "军团3", "军团4": "军团4", "军团5": "军团5", "军团6": "军团6",
    "legion4": "军团4", "legion3": "军团3", "legion5": "军团5", "legion2": "军团2",
    "legion": "军团1", "AI军团": "军团1", "ai-legion": "军团1", "aijuntuan": "军团1",
    "agent": "军团1",
    "李宜晋": "老板", "liyijin": "老板",
}
OWNER = "老板"  # 老板的提交只进经验库，不出"给他的反馈"

HIT = re.compile(r"fix|bug|修复|修正|纠偏|坑|踩坑|回滚|revert|兜底|降级|兼容|被否|死路|不可用|禁用|禁止|必须|不能|超时|失败|崩|卡|漂移|偏移|覆盖|冲突|卡死|内存|OOM|限流|风控|白屏|空白|抖|闪|错位|糊|错了|重做", re.I)
NOISE = re.compile(r"^\s*(docs|doc|chore|style)\s*[:(]", re.I)
WEAK = re.compile(r"^\s*(docs|chore)?\s*[:：]?\s*(同步|追平|补记|镜像|更新台账|索引|目录)", re.I)
# 明确"修过一次"的强信号，用来标记这条经验是真踩过坑
STRONG = re.compile(r"fix|bug|修复|修正|纠偏|踩坑|回滚|revert|被否|死路|不可用|错位|错|崩|卡死|白屏|漂移", re.I)

RULES = [
    (("覆盖", "冲突", "并发", "mtime", "执行线"),
     "改共享文件/共享台账前先取基线（max id、mtime 标记）并写前复核，用锚点唯一补丁 + 原子替换，改完回读；不要整文件重写。"),
    (("漂移", "偏移", "对齐", "错位", "滞后", "帧"),
     "时间轴以帧数为唯一真值：任一段音频或画面长度变化后整链重算并过 GATE，禁止只换局部还指望对齐。"),
    (("回滚", "revert", "撤销", "重做"),
     "同一路径出现回滚说明方案本身错了：先写死判死条件与被否清单，再谈下一版，不要叠补丁。"),
    (("超时", "卡死", "卡在", "重试", "重连", "hang", "下载"),
     "卡死先做最小可复现（单点、单文件、单命令），确认根因再改；禁止在整链上反复重试碰运气。"),
    (("兜底", "降级", "白屏", "空态", "失败", "断"),
     "每个外部依赖都要有降级出口（空态可重试、失败可手动、断线可补拉），默认走可用路径而不是异常路径。"),
    (("禁用", "禁止", "被否", "死路", "不可用", "别再"),
     "被否定的路线写进\"勿重试\"清单并注明否决原因，动手前先读，避免重复踩。"),
    (("必须", "强制", "硬约束", "只能", "不能", "门禁", "闸"),
     "硬约束要变成机检门禁（脚本返回码/阈值），不要只写在文档里靠自觉。"),
    (("风控", "限流", "上传失败", "平台侧", "审核"),
     "平台侧拦截是不可控边界：先留人工/半自动兜底，别把交付绑死在自动化上。"),
    (("OOM", "内存", "显存", "体积", "MB", "GB", "体积大"),
     "模型与素材有体积红线：大文件不进库、不原生入仓，走 CDN/外链，渲染前先算体积。"),
    (("字体", "中文", "编码", "乱码", "GBK", "UTF"),
     "中文路径/编码先固定：显式 UTF-8、路径加引号、脚本用绝对路径，别依赖默认编码。"),
    (("简化", "low", "接地气", "假", "不像", "观感", "抽帧"),
     "观感类否决不看参数看三帧：抽首/中/尾帧自己看一眼再交，参数达标≠人看着对。"),
    (("口径", "对齐标准", "差异表", "规则", "policy"),
     "同一件事只允许一份口径文件（rules/*.json）：改动先改口径，再改脚本，最后改文档，避免三处打架。"),
    (("双高亮", "高亮", "堆叠", "遮挡", "层级", "收缩", "窄屏", "留白", "双头部", "fixed", "sticky"),
     "界面问题先定唯一真源（谁亮、谁在上、谁收窄），别用两套状态各自判断；改完窄屏和桌面各截一帧对比。"),
    (("404", "路由", "尾斜杠", "index.html", "跳转", "链接"),
     "路由/路径类先复现最小 URL，再补默认映射与兜底跳转；别让前端靠猜路径。"),
    (("竞态", "race", "时序", "状态标签", "状态机", "落库"),
     "状态机先列全状态与迁移，未知状态必须有默认映射与可见标签，否则会静默吞单。"),
    (("两态", "入口", "交互", "按钮", "切换"),
     "交互只留一条主路径：默认态就是最可能用到的态，次要入口常驻可见，别靠用户记忆切换。"),
    (("抠", "封面", "素材", "建档", "模板", "片型"),
     "素材按片型配位建档：先定模板位（张数/比例/用途），缺位不硬凑，缺就报缺。"),
    (("tmix", "去抖", "电平", "响度", "调色", "稳像"),
     "画面/声音参数一次只动一个变量，动完抽帧+测电平；一次改四样等于没改。"),
    (("worktree", "detached", "HEAD:", "同一 checkout", "执行线", "非快进", "fast-forward"),
     "多条执行线共用同一 checkout 时：改前先看 status，提交/推送走独立 worktree 隔离；detached HEAD 必须 push HEAD:<branch>，推分支名会把旧 master 推上去并被判非快进。"),
]
FALLBACK_RULE = "同类改动先翻一遍历史提交里的处理方式再动手，修完把结论写回军规，别只写聊天。"


def sh(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return default


def dump_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def match_rules(text):
    hits = [r for keys, r in RULES if any(k.lower() in text.lower() for k in keys)]
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=0)
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--repo", action="append", default=[])
    args = ap.parse_args()

    repos = [tuple(r.split("=", 1)) for r in args.repo] if args.repo else DEFAULT_REPOS
    os.makedirs(OUT_ROOT, exist_ok=True)
    state_path = os.path.join(OUT_ROOT, "_state.json")
    index_path = os.path.join(OUT_ROOT, "_rules_index.json")

    state = {"seen": []} if args.full else load_json(state_path, {"seen": []})
    index = {} if args.full else load_json(index_path, {})
    seen = set(state.get("seen", []))

    new_items, weak_count = [], 0
    for name, repo in repos:
        if not os.path.isdir(repo):
            print(f"[skip] {name}: 目录不存在 {repo}", file=sys.stderr)
            continue
        fmt = "%H\x1f%h\x1f%an\x1f%ad\x1f%s\x1f%b\x1e"
        gargs = ["log", "--no-merges", f"--pretty=format:{fmt}", "--date=short"]
        if args.days:
            gargs.append(f"--since={args.days} days ago")
        res = sh(repo, *gargs)
        if res.returncode != 0:
            print(f"[skip] {name}: git log 失败 {res.stderr[:120]}", file=sys.stderr)
            continue
        for rec in res.stdout.split("\x1e"):
            rec = rec.strip("\n")
            if not rec:
                continue
            parts = rec.split("\x1f")
            if len(parts) < 6:
                continue
            full, short, author, date, subject, body = parts[:6]
            key = f"{name}:{full}"
            if key in seen:
                continue
            seen.add(key)

            text = f"{subject}\n{body or ''}"
            if WEAK.search(subject) and not HIT.search(subject):
                continue
            if NOISE.search(subject) and not HIT.search(subject):
                continue
            if not HIT.search(text):
                continue

            rules = match_rules(text)
            strong = bool(STRONG.search(text))
            if not rules:
                weak_count += 1  # 未归纳：不入规则库，只进 LESSONS 的待补清单

            new_items.append({
                "repo": name, "sha": short, "member": MEMBER_ALIASES.get(author.strip(), author.strip()),
                "author": author.strip(), "date": date, "subject": subject.strip(),
                "body": (body or "").strip().splitlines()[:3],
                "rules": rules, "strong": strong,
            })

    today = datetime.now().strftime("%Y-%m-%d")
    new_rules, boosted_rules = [], []

    for it in new_items:
        for rule in it["rules"]:
            ent = index.setdefault(rule, {"count": 0, "first": today, "members": [], "sources": []})
            ent["count"] += 1
            if it["member"] not in ent["members"]:
                ent["members"].append(it["member"])
            src = f"{it['repo']}@{it['sha']}"
            if src not in ent["sources"]:
                ent["sources"].append(src)
            if ent["count"] == 1:
                new_rules.append(rule)
            elif ent["count"] <= 3:
                boosted_rules.append(rule)

    ranked = sorted(index.items(), key=lambda kv: (-kv[1]["count"], kv[0]))

    if not args.dry:
        # RULES.md 军规排行
        lines = [f"# 军团军规（自动归纳自 git 提交）", "",
                 f"更新：{today} · 共 {len(index)} 条 · 覆盖提交 {len(seen)} 个", "",
                 "> 机器生成，请勿手改。每次交付前只读前 6 条即可。", ""]
        for i, (rule, ent) in enumerate(ranked, 1):
            lines.append(f"{i}. **{rule}**")
            lines.append(f"   - 命中 {ent['count']} 次 · {', '.join(ent['members'])} · 首次 {ent['first']}")
            lines.append(f"   - 来源：{', '.join(ent['sources'][:4])}{' …' if len(ent['sources']) > 4 else ''}")
        with open(os.path.join(OUT_ROOT, "RULES.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

        # LESSONS.md 批次流水
        with open(os.path.join(OUT_ROOT, "LESSONS.md"), "a", encoding="utf-8") as f:
            f.write(f"\n## {today} 批次 · 新提交 {len(new_items)} 条 / 新军规 {len(new_rules)} 条 / 升频 {len(boosted_rules)} 条\n\n")
            if new_rules:
                f.write("### 本批新归纳\n")
                for r in new_rules:
                    f.write(f"- {r}（{', '.join(index[r]['members'])}）\n")
            if boosted_rules:
                f.write("\n### 再次撞到（说明还没形成肌肉记忆）\n")
                for r in dict.fromkeys(boosted_rules):
                    f.write(f"- {r}（累计 {index[r]['count']} 次）\n")
            f.write("\n### 本批提交\n")
            for it in new_items:
                f.write(f"- {it['member']} · {it['repo']}@{it['sha']} · {it['date']} · {it['subject']}\n")
            pending = [it for it in new_items if not it["rules"]]
            if pending:
                f.write(f"\n### 未归纳（{len(pending)} 条，规则库还缺这一类，下次补关键词）\n")
                for it in pending:
                    f.write(f"- {it['member']} · {it['repo']}@{it['sha']} · {it['subject']}\n")
            f.write("\n")

        # 成员反馈
        by_member = {}
        for it in new_items:
            if it["member"] == OWNER:
                continue
            by_member.setdefault(it["member"], []).append(it)
        for member, items in by_member.items():
            safe = re.sub(r"[^\w\u4e00-\u9fa5]", "_", member)
            his_rules = {}
            for it in items:
                for r in it["rules"]:
                    his_rules[r] = his_rules.get(r, 0) + 1
            ordered = sorted(his_rules.items(), key=lambda kv: (-kv[1], -index[kv[0]]["count"]))
            out = [f"# 给{member}的反馈 · {today}", "",
                   f"从你本轮 {len(items)} 条提交里抽出来的，对着改就行：", "",
                   "## 置顶（按可能撞到的概率排序）", ""]
            for r, _n in ordered[:6]:
                g = index[r]["count"]
                out.append(f"- {r}")
                out.append(f"  - 本批来自你 {_n} 条；全军团累计 {g} 次")
            out += ["", "## 你本批的提交 → 对应经验", ""]
            for it in items[:10]:
                out.append(f"### {it['subject']}")
                out.append(f"`{it['repo']}@{it['sha']}` · {it['date']} · 信号：{'踩过' if it['strong'] else '一般'}")
                for r in it["rules"]:
                    out.append(f"- {r}")
                out.append("")
            with open(os.path.join(OUT_ROOT, f"{safe}.md"), "w", encoding="utf-8") as f:
                f.write("\n".join(out) + "\n")

        dump_json(os.path.join(OUT_ROOT, "_feedback.json"),
                  {"generated": today, "new_count": len(new_items), "weak": weak_count,
                   "new_rules": new_rules, "items": new_items})
        dump_json(index_path, index)
        state["seen"] = sorted(seen)
        state["updated"] = today
        dump_json(state_path, state)

        top = ranked[:6]
        with open(os.path.join(OUT_ROOT, "README.md"), "w", encoding="utf-8") as f:
            f.write(f"# 军团 git 经验回流\n\n更新 {today} · 提交 {len(seen)} · 军规 {len(index)}\n\n")
            f.write("生成：`python skills/legion-git-experience/scripts/harvest.py`\n\n")
            f.write("## 必读 6 条\n")
            for i, (r, ent) in enumerate(top, 1):
                f.write(f"{i}. {r}（{ent['count']} 次）\n")
            f.write("\n## 文件\n- RULES.md 军规排行\n- LESSONS.md 批次流水\n")
            for m in sorted(by_member):
                f.write(f"- {m}.md\n")

    print(f"新提交 {len(new_items)} 条 · 新军规 {len(new_rules)} 条 · 升频 {len(set(boosted_rules))} 条 · 无规则命中 {weak_count} 条")
    print("触及成员：" + ", ".join(sorted({i['member'] for i in new_items})))
    for i, (r, ent) in enumerate(ranked[:6], 1):
        print(f"  {i}. [{ent['count']}] {r[:46]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

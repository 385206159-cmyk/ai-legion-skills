#!/usr/bin/env python3
"""账号拆解报告生成：读 account.json + asr 句子，输出 report_data.json 与 report.md。

用法：
  python dy_analyze.py --work <采集目录> --out <报告目录> [--top 5]

目录约定：
  <work>/account.json
  <work>/asr/<aweme_id>/sentences.json      （dy_asr.py 产物）
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import statistics
import sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

FIX = {"金剧": "金句", "金据": "金句", "口薄": "口播", "口播金剧": "口播金句"}

HOOK_NUM = re.compile(r"(\d|[一二两三四五六七八九十百千万亿]{1,3}(个|条|步|倍|万|秒|天|月|年|块|元))")
HOOK_Q = re.compile(r"(怎么|如何|为什么|为什么说|是不是|能不能|要不要)")
HOOK_CON = re.compile(r"(别|不要|千万别|错了|误区|反常识|其实不是)")
CTA = re.compile(r"(评论区|留言|关注|点赞|收藏|私信|主页|领取|发给你|回复|链接|加我|找我)")

NEED = re.compile(r"(求带|带我|教我|帮我|想要|求个|求一|怎么收费|多少钱|报价|接单|代做|能帮我)")
ASK = re.compile(r"(怎么|如何|为什么|能不能|可以吗|有没有|是否|哪里|多久|什么工具|用的什么)")
BURDEN = re.compile(r"(难|复杂|麻烦|没时间|学不会|看不懂|搞不定|贵|坑|风险|靠谱|割韭菜|智商税|稳定吗)")
DEMAND_IMG = re.compile(r"(找客户|获客|变现|接单|起号|涨粉|流量|转化|私域|落地|交付|报价|收费|工具|模板|工作流|提示词|数字人|剪辑)")


def fix(t: str) -> str:
    for k, v in FIX.items():
        t = t.replace(k, v)
    return t


def classify_comment(t: str) -> str:
    if NEED.search(t):
        return "明确需求"
    if ASK.search(t) or ("?" in t or "？" in t):
        return "高价值提问"
    if BURDEN.search(t):
        return "负担顾虑"
    return "常规互动"


def hook_type(t: str) -> str:
    if HOOK_CON.search(t):
        return "反常识钩子"
    if HOOK_NUM.search(t):
        return "数据钩子"
    if HOOK_Q.search(t):
        return "提问钩子"
    if t.startswith("我") or "我" in t[:6]:
        return "自述钩子"
    return "陈述钩子"


def cta_type(t: str) -> str:
    if not CTA.search(t):
        return "无明确引导"
    if "评论区" in t or "留言" in t:
        return "评论区留言领取"
    if "关注" in t:
        return "关注引导"
    if "私信" in t or "找我" in t or "加我" in t:
        return "私信承接"
    return "泛引导"


def golden(sents: list[dict]) -> list[dict]:
    """可复用金句：短、有观点、带数字/对比/条件，去掉纯过渡句。"""
    out = []
    for s in sents:
        t = s["text"].strip("，。、 ")
        if not (10 <= len(t) <= 46):
            continue
        score = 0
        score += 2 if re.search(r"\d", t) else 0
        score += 2 if re.search(r"(不是|而是|却|但|其实|因为|所以|只有|就)", t) else 0
        score += 1 if re.search(r"(你|我们|大家)", t) else 0
        score -= 2 if re.search(r"(接下来|然后|首先|最后我们|然后我们)", t) else 0
        if score >= 3:
            out.append({"start": s["start"], "text": s["text"], "score": score})
    out.sort(key=lambda x: x["score"], reverse=True)
    return out[:5]


def split_phases(sents: list[dict], dur: float) -> dict:
    if not sents:
        return {}
    hook = [s for s in sents if s["start"] < min(8.0, dur * 0.18)][:3] or sents[:1]
    tail = [s for s in sents if s["start"] > dur - min(12.0, dur * 0.25)][-3:] or sents[-1:]
    body = [s for s in sents if s not in hook and s not in tail]
    return {"hook": hook, "body": body, "tail": tail}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, type=pathlib.Path)
    ap.add_argument("--out", required=True, type=pathlib.Path)
    ap.add_argument("--top", type=int, default=5)
    a = ap.parse_args()

    acct = json.loads((a.work / "account.json").read_text(encoding="utf-8"))
    works = acct["works"]
    a.out.mkdir(parents=True, exist_ok=True)

    asr_dir = a.work / "asr"
    for w in works:
        f = asr_dir / w["aweme_id"] / "sentences.json"
        w["sentences"] = [dict(s, text=fix(s["text"])) for s in json.loads(f.read_text(encoding="utf-8"))] if f.exists() else []
        w["duration"] = round((w.get("duration_ms") or 0) / 1000, 2)

    diggs = [w["digg"] for w in works]
    med = statistics.median(diggs) if diggs else 0
    talks = sorted(works, key=lambda x: x["digg"], reverse=True)[: a.top]
    for w in works:
        w["is_hit"] = w["digg"] >= max(med * 2, 300)

    # 评论汇总（按文本去重，表情/纯语气词不算有效信号）
    seen_txt = set()
    all_comments = []
    for w in works:
        for c in (w.get("comments") or []):
            key = re.sub(r"[^\w\u4e00-\u9fff]", "", c["text"])[:40]
            if not key or key in seen_txt:
                continue
            seen_txt.add(key)
            all_comments.append((w, c))
    cats = Counter(classify_comment(c["text"]) for _, c in all_comments)
    hi = sorted(all_comments, key=lambda x: x[1]["digg"], reverse=True)[: 12]
    demand = [c for _, c in all_comments if NEED.search(c["text"]) or (ASK.search(c["text"]) and len(c["text"]) >= 8)]
    demand_kw = Counter()
    for d in demand:
        for m in DEMAND_IMG.findall(d["text"]):
            demand_kw[m] += 1

    # 选题：过滤“求一个/我也想要”这类无信息量求带，优先带具体对象的提问
    topics = []
    used = set()
    MEANINGFUL = re.compile(r"(工作流|模板|提示词|代码|教程|工具|软件|模型|接单|报价|收费|客户|获客|起号|涨粉|"
                            r"怎么|如何|为什么|能不能|有没有|用什么|哪个|配置|部署|安装|报错|中断|卡住|失败|连起来|接入)")
    for _, c in sorted(all_comments, key=lambda x: (classify_comment(x[1]["text"]) in ("明确需求", "高价值提问"), x[1]["digg"]), reverse=True):
        raw = re.sub(r"\[[^\]]*\]", "", c["text"]).strip()
        raw = re.sub(r"^[，,。.\s]+", "", raw)
        if len(raw) < 8 or raw in used:
            continue
        if not MEANINGFUL.search(raw):
            continue  # “求一个”“我也想要”这类无对象求带不进选题
        used.add(raw)
        tt = topic_title(raw)
        if any(t["选题"] == tt for t in topics):
            continue
        topics.append({"需求原声": raw, "选题": tt, "点赞": c["digg"], "来源作品": c["aweme_id"],
                       "类型": classify_comment(c["text"])})
        if len(topics) >= 8:
            break

    data = {
        "account": {k: acct.get(k) for k in ("nickname", "unique_id", "follower", "liked", "works_count", "sec_uid", "profile_url", "fetched_at")},
        "stats": {"works": len(works), "median_digg": med, "hits": sum(1 for w in works if w["is_hit"]),
                  "comments_sampled": len(all_comments)},
        "works": works, "talks": [w["aweme_id"] for w in talks],
        "comment_cats": cats.most_common(), "comment_demand_kw": demand_kw.most_common(8),
        "hot_comments": [{"text": c["text"], "digg": c["digg"], "aweme_id": c["aweme_id"]} for _, c in hi],
        "topics": topics,
    }
    (a.out / "report_data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---------- Markdown ----------
    L = []
    ac = data["account"]
    L.append(f"# {ac['nickname']} · 抖音账号拆解报告\n")
    L.append(f"抓取时间：{ac['fetched_at']}　主页：{ac['profile_url']}\n")
    L.append("## 一、账号概览\n")
    L.append(f"- 抖音号：{ac['unique_id'] or '未公开'}　粉丝：{ac['follower'] or '未知'}　获赞：{ac['liked'] or '未知'}")
    L.append(f"- 抓取作品：{data['stats']['works']} 条；点赞中位数 {med:.0f}；判定爆款 {data['stats']['hits']} 条")
    L.append(f"- 评论样本：{data['stats']['comments_sampled']} 条\n")

    L.append("## 二、作品数据（按点赞降序）\n")
    L.append("| # | 作品 | 时长 | 点赞 | 评论 | 收藏 | 转发 | 爆款 |")
    L.append("|---|---|---|---|---|---|---|---|")
    for i, w in enumerate(sorted(works, key=lambda x: x["digg"], reverse=True)[: 10], 1):
        L.append(f"| {i} | {w['desc'][:26].replace('|','/')} | {w['duration']}s | {w['digg']} | {w['comment']} | {w['collect']} | {w['share']} | {'★' if w['is_hit'] else ''} |")
    L.append("")

    L.append("## 三、爆款逐条拆解\n")
    for w in talks:
        sents = w["sentences"]
        if not sents:
            L.append(f"### {w['desc'][:30]}\n\n（未转写成功，跳过结构拆解）\n")
            continue
        ph = split_phases(sents, w["duration"])
        L.append(f"### {w['desc'][:40]}\n")
        L.append(f"数据：{w['digg']} 赞 / {w['comment']} 评 / {w['collect']} 藏 / {w['share']} 转，时长 {w['duration']}s，作品链接 {w['url']}\n")
        L.append(f"- 开场类型：{hook_type(ph['hook'][0]['text'])}　结尾引导：{cta_type(ph['tail'][-1]['text'] if ph['tail'] else '')}")
        L.append("")
        L.append("| 时间段 | 段落 | 口播原文 | 点评 |")
        L.append("|---|---|---|---|")
        for label, seg in (("开场", ph["hook"]), ("展开", ph["body"]), ("收尾", ph["tail"])):
            if not seg:
                continue
            txt = " / ".join(s["text"] for s in seg)[:260]
            span = f"{seg[0]['start']:.0f}-{seg[-1]['end']:.0f}s"
            L.append(f"| {span} | {label} | {txt.replace('|','/')} | {segment_note(label, seg)} |")
        L.append("")
        g = golden(sents)
        if g:
            L.append("可复用金句：")
            for x in g:
                L.append(f"- `{x['start']:.0f}s` {x['text']}")
            L.append("")

    L.append("## 四、评论区需求画像\n")
    total = sum(cats.values()) or 1
    L.append("| 类型 | 条数 | 占比 |")
    L.append("|---|---|---|")
    for k, v in cats.most_common():
        L.append(f"| {k} | {v} | {v/total*100:.0f}% |")
    L.append("")
    if demand_kw:
        L.append("高频需求词：" + "、".join(f"{k}({v})" for k, v in demand_kw.most_common(8)) + "\n")
    if data["hot_comments"]:
        L.append("高赞评论 TOP：")
        for c in data["hot_comments"][:8]:
            L.append(f"- [{c['digg']} 赞] {c['text'][:60]}")
        L.append("")

    L.append("## 五、高价值选题（带评论依据）\n")
    L.append("| # | 选题 | 依据（评论原声） | 验证指标 |")
    L.append("|---|---|---|---|")
    for i, t in enumerate(topics[:6], 1):
        L.append(f"| {i} | {topic_title(t['需求原声'])} | {t['需求原声'][:40]} | 发布 48h 内该选题评论中同类提问占比 |")
    L.append("")

    L.append("## 六、二创脚本（3 条，沿用已验证结构）\n")
    for i, t in enumerate(topics[:3], 1):
        title = topic_title(t["需求原声"])
        L.append(f"### 脚本 {i}｜{title}\n")
        L.append("1. **开场（0-5s，数据钩子）**：先给一个可核对的反差数字或结果，不铺垫。")
        L.append(f"2. **展开（5-35s，清单/案例）**：围绕「{t['需求原声'][:24]}」给 3 步可执行动作，每步一句结论 + 一个反例。")
        L.append("3. **收尾（35-45s，评论区承接）**：把模板/清单打包，引导在评论区留关键词领取，并承诺下一条讲什么。\n")

    L.append("## 七、结论与下一步\n")
    L.append(f"- 该账号当前爆款率 {data['stats']['hits']}/{data['stats']['works']}；爆款集中在 {', '.join(hook_type(w['sentences'][0]['text']) for w in talks if w['sentences']) }。")
    L.append(f"- 评论区最大缺口：{cats.most_common(1)[0][0] if cats else '样本不足'}；可直接承接的需求词：{'、'.join(k for k, _ in demand_kw.most_common(3)) or '样本不足'}。")
    L.append("- 下一步：按第五节选题排 2 周发布节奏，每条配第六节脚本；发布后 48h 回填评论，再次运行本流程做迭代对比。\n")

    (a.out / "report.md").write_text("\n".join(L), encoding="utf-8")
    print(f"[report] {a.out / 'report.md'}")
    return 0


def segment_note(label: str, seg: list[dict]) -> str:
    txt = "".join(s["text"] for s in seg)
    notes = []
    if label == "开场":
        notes.append(f"{hook_type(seg[0]['text'])}：{'有数字锚点' if HOOK_NUM.search(txt) else '无数字锚点'}")
        notes.append("前 3 秒信息密度" + ("高" if len(txt) / max(1, seg[-1]['end']) > 6 else "一般"))
    elif label == "展开":
        notes.append("清单化" if re.search(r"(第一|第二|首先|然后|三个|几步|一步)", txt) else "叙述型（可改清单）")
        notes.append("有案例" if re.search(r"(比如|案例|有个|之前)", txt) else "缺案例")
    else:
        notes.append(cta_type(seg[-1]["text"]))
        notes.append("有下一步承诺" if re.search(r"(下一条|下次|明天|接着)", txt) else "无后续钩子")
    return "；".join(notes)


def topic_title(raw: str) -> str:
    t = raw.strip("？?！!。 ")
    t = re.sub(r"^(请问|老师|大佬|博主|你好)[，, ]*", "", t)
    if re.search(r"(找客户|获客)", t):
        return "从 0 到第一个客户：可复用的获客动作清单"
    if re.search(r"(多少钱|收费|报价)", t):
        return "这套工具/服务到底怎么收费：三档报价与交付边界"
    if re.search(r"(怎么|如何)", t):
        return f"手把手：{t[:18]}"
    if re.search(r"(模板|工作流|提示词)", t):
        return "整套工作流/模板拆开讲：从输入到交付"
    return f"回应评论区：{t[:20]}"


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""行业聚合：把 N 个同行业账号的拆解结果，合成「行业爆款公式 + 选题 + 可直接开拍的制作包」。

用法：
  python dy_industry.py --industry 装企 --accounts "dir1,dir2,dir3" --out 输出目录
  python dy_industry.py --industry 装企 --library accounts_library.json --out 输出目录

每个 dir 需要：account.json（dy_collect 产物）、asr/<id>/sentences.json（dy_asr 产物，可选）。
行业档案来自同目录 industries.json；拍摄纪律引用 local-biz-video/industries/*.md，不复制。
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import statistics
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.stdout.reconfigure(encoding="utf-8")
import dy_analyze as da  # noqa: E402

SKILL_DIR = pathlib.Path(__file__).parent.parent
INDUSTRIES = json.loads((SKILL_DIR / "industries.json").read_text(encoding="utf-8"))["industries"]


def _ym(ts) -> str:
    if not ts:
        return "—"
    try:
        import datetime
        return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m")
    except Exception:
        return "—"


def load_account(dirp: pathlib.Path) -> dict:
    acc = json.loads((dirp / "account.json").read_text(encoding="utf-8"))
    uniq, seen = [], set()
    for w in acc["works"]:
        if w["aweme_id"] in seen:
            continue
        seen.add(w["aweme_id"])
        uniq.append(w)
    acc["works"] = uniq
    for w in acc["works"]:
        f = dirp / "asr" / w["aweme_id"] / "sentences.json"
        w["sentences"] = [dict(s, text=da.fix(s["text"])) for s in json.loads(f.read_text(encoding="utf-8"))] if f.exists() else []
    diggs = [w["digg"] for w in acc["works"]] or [0]
    med = statistics.median(diggs)
    acc["_median"] = med
    acc["_hits"] = [w for w in acc["works"] if w["digg"] >= max(med * 2, 300)]
    return acc


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--industry", required=True)
    ap.add_argument("--accounts", default="", help="逗号分隔的采集目录")
    ap.add_argument("--library", type=pathlib.Path)
    ap.add_argument("--out", required=True, type=pathlib.Path)
    ap.add_argument("--append-notes", type=pathlib.Path, help="人工判断段落，追加到报告末尾")
    ap.add_argument("--html", action="store_true", help="同时输出一页 HTML 作战板")
    a = ap.parse_args()

    key = a.industry
    if key not in INDUSTRIES:
        for k, v in INDUSTRIES.items():
            if key in v["aliases"]:
                key = k
                break
        else:
            raise SystemExit(f"未知行业：{a.industry}；可用：{'、'.join(INDUSTRIES)}")
    prof = INDUSTRIES[key]

    dirs = [pathlib.Path(p.strip()) for p in a.accounts.split(",") if p.strip()]
    if a.library and a.library.exists():
        lib = json.loads(a.library.read_text(encoding="utf-8"))
        for item in lib.get(key, []):
            if item.get("dir"):
                dirs.append(pathlib.Path(item["dir"]))
    if not dirs:
        raise SystemExit("没有可聚合的账号目录")

    accts = []
    for d in dirs:
        try:
            accts.append(load_account(d))
        except Exception as e:
            print(f"[skip] {d} {str(e)[:60]}")

    # ---- 聚合 ----
    hits = [(acc, w) for acc in accts for w in acc["_hits"]]
    hooks, ctas, durs, ratios = Counter(), Counter(), [], []
    for acc, w in hits:
        if w["sentences"]:
            hooks[da.hook_type(w["sentences"][0]["text"])] += 1
            ctas[da.cta_type(w["sentences"][-1]["text"])] += 1
        durs.append(round((w["duration_ms"] or 0) / 1000))
        if w["digg"]:
            ratios.append(w["collect"] / w["digg"])

    gold, seen = [], set()
    for acc, w in hits:
        cand = []
        for s in w["sentences"]:
            t = s["text"].strip("，。、 ")
            han = len(re.findall(r"[\u4e00-\u9fff]", t))
            if not (12 <= len(t) <= 60) or han < 8:
                continue
            if han / max(len(t), 1) < 0.5:
                continue
            score = 0
            score += 2 if re.search(r"\d", t) else 0
            score += 2 if re.search(r"(不是|而是|却|但|其实|因为|所以|只有|就|千万|别)", t) else 0
            score += 1 if re.search(r"(你|我们|大家|业主)", t) else 0
            score -= 2 if re.search(r"(接下来|然后|首先|最后我们)", t) else 0
            if score >= 2:
                cand.append({"start": s["start"], "text": s["text"], "score": score})
        cand.sort(key=lambda x: x["score"], reverse=True)
        for g in cand[:3]:
            t = g["text"].strip()
            if t in seen:
                continue
            seen.add(t)
            gold.append({"account": acc["nickname"], "aweme": w["aweme_id"], "start": g["start"], "text": t})
    gold = gold[:10]

    cmts, seen_c = [], set()
    for acc in accts:
        for w in acc["works"]:
            for c in (w.get("comments") or []):
                k = re.sub(r"[^\w\u4e00-\u9fff]", "", c["text"])[:40]
                if not k or k in seen_c:
                    continue
                seen_c.add(k)
                cmts.append({"account": acc["nickname"], "text": c["text"], "digg": c["digg"],
                             "cat": da.classify_comment(c["text"])})
    cat_cnt = Counter(c["cat"] for c in cmts)
    evidence = sorted(cmts, key=lambda x: x["digg"], reverse=True)[:10]

    # ---- 选题：行业母题 × 同行爆款结构 ----
    topics = []
    for i, t in enumerate(prof["topics"]):
        topics.append({
            "name": f"{t}｜{prof['hook_material'][i % len(prof['hook_material'])]}",
            "basis": f"行业母题「{t}」；同行爆款 {len(hits)} 条里 {hooks.most_common(1)[0][0] if hooks else '—'} 最常见",
            "metric": "48h：评论区留资人数/播放 ≥1% 且同城播放占比 >60%",
        })
    while len(topics) < 10:
        m = prof["core_pain"][len(topics) % len(prof["core_pain"])]
        topics.append({"name": f"回应业主/客户：「{m}」", "basis": "同行业评论区高频顾虑",
                       "metric": "48h：该类提问在原声里出现 ≥3 条"})

    data = {
        "industry": key, "accounts": [{"nickname": x["nickname"], "unique_id": x.get("unique_id"),
                                       "follower": x.get("follower"), "works": len(x["works"]),
                                       "hits": len(x["_hits"]), "median": x["_median"]} for x in accts],
        "hits": len(hits), "hooks": hooks.most_common(), "ctas": ctas.most_common(),
        "duration_median": statistics.median(durs) if durs else 0,
        "collect_ratio": round(statistics.median(ratios), 2) if ratios else 0,
        "golden": gold, "comment_cats": cat_cnt.most_common(), "evidence": evidence, "topics": topics,
        "hit_list": [{"account": acc["nickname"], "desc": w["desc"][:50], "digg": w["digg"],
                      "comment": w["comment"], "duration": round((w["duration_ms"] or 0) / 1000),
                      "date": _ym(w.get("create_time"))}
                     for acc, w in sorted(hits, key=lambda p: p[1]["digg"], reverse=True)[:10]],
    }
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "industry_data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- Markdown ----
    L = [f"# {key}行业 · 同行爆款拆解与制作包\n",
         f"样本：{len(accts)} 个同行业账号、{sum(len(x['works']) for x in accts)} 条作品、{len(hits)} 条爆款"
         f"（判定口径：赞 ≥ max(账号点赞中位数×2, 300)）\n",
         "## 一、对标账号\n", "| 账号 | 抖音号 | 粉丝 | 抓取 | 爆款 | 点赞中位 |", "|---|---|---|---|---|---|"]
    for x in data["accounts"]:
        L.append(f"| {x['nickname']} | {x['unique_id'] or '—'} | {x['follower'] or '—'} | {x['works']} | {x['hits']} | {x['median']:.0f} |")
    L.append("")
    L.append("### 爆款样本（按点赞排序）\n")
    L.append("| 账号 | 作品 | 发布 | 赞 | 评论 | 时长 |")
    L.append("|---|---|---|---|---|---|")
    for h in data["hit_list"]:
        L.append(f"| {h['account']} | {h['desc'] or '—'} | {h['date']} | {h['digg']} | {h['comment']} | {h['duration'] or '—'}s |")
    old = [h for h in data["hit_list"][:3] if h["date"] != "—" and h["date"] < "2026-06"]
    if len(old) == 3:
        L.append("\n> 注意：点赞前三全部发布于 2026-06 之前，属历史爆款，现行结构可能已失效；需另找近 90 天有爆款的同类号。")
    L.append("")

    L.append("## 二、这个行业的爆款公式\n")
    L.append(f"- 开场类型分布：{'、'.join(f'{k} {v}' for k, v in data['hooks'])}")
    L.append(f"- 收尾引导分布：{'、'.join(f'{k} {v}' for k, v in data['ctas'])}")
    if data["ctas"] and data["ctas"][0][0] == "无明确引导":
        L.append(f"  - 判断：{data['ctas'][0][1]}/{len(hits)} 条爆款结尾没有承接动作——同行在做流量，不做留资。这是我们最容易拿到的差距。")
    L.append(f"- 爆款时长中位数：{data['duration_median']:.0f}s（这个行业不靠短，靠把一件事讲完）")
    L.append(f"- 收藏/点赞中位数：{data['collect_ratio']}（工具性/可回看内容才存得下来）")
    L.append(f"- 客户脑子里只有三件事：{'、'.join(prof['core_pain'])}")
    L.append(f"- 可用钩子素材：{'、'.join(prof['hook_material'])}\n")
    L.append(f"> 拍摄纪律直接沿用 `{prof['checklist'] or 'local-biz-video/industries'}`：{('；'.join(prof['forbidden']))}\n")

    L.append("## 三、口播原句（ASR 转写，个别字有误，供结构参考）\n")
    for g in gold:
        L.append(f"- `{g['start']:.0f}s`（{g['account']}）{g['text']}")
    L.append("")

    L.append("## 四、评论区在问什么\n")
    L.append("| 类型 | 条数 |")
    L.append("|---|---|")
    for k, v in data["comment_cats"]:
        L.append(f"| {k} | {v} |")
    L.append("")
    for e in evidence[:8]:
        clean = re.sub(r"\[[^\]]*\]", "", e["text"])[:60]
        L.append(f"- [{e['digg']} 赞｜{e['cat']}]（{e['account']}）{clean}")
    L.append("")

    L.append("## 五、选题清单（按客户决策顺序）\n")
    L.append("| # | 选题 | 依据 | 验证口径 |")
    L.append("|---|---|---|---|")
    for i, t in enumerate(topics, 1):
        L.append(f"| {i} | {t['name']} | {t['basis']} | {t['metric']} |")
    L.append("")

    L.append("## 六、三条可直接开拍的制作单\n")
    for i, t in enumerate(topics[:3], 1):
        L.append(f"### 制作单 {i}｜{t['name']}\n")
        L.append("**0-5s 钩子**：直接给可核对的东西——" + prof["hook_material"][(i - 1) % len(prof["hook_material"])] + "。画面：近景实拍，不铺 BGM 前奏。")
        L.append(f"**5-35s 展开**：围绕「{t['name'].split('｜')[0]}」讲三步，每步一句结论 + 一个反例；画面跟着手上的动作走。")
        L.append(f"**35-50s 收尾**：{prof['cta']}。画面回到人，说清下一步。\n")
        L.append("验收：有具体数字（钱/平米/工期）／画面能看出是真实现场／有一个人对结果负责／有本地信号（小区名、街道、方言）。\n")

    L.append("## 七、交接\n")
    L.append(f"- 要开拍：按 `{prof['checklist'] or 'local-biz-video'}` 的行业清单准备场景与道具；实拍，不用 AI 图充当实力证据。")
    L.append("- 要出数字人讲解版：走 `dh-explainer`。要出成片节奏与卡点：走 `zm-film-produce`。")
    L.append("- 每发一条，48h 回填评论，再跑一次本流程，用同口径对比。\n")

    if a.append_notes and a.append_notes.exists():
        L.append(a.append_notes.read_text(encoding="utf-8"))

    md_path = a.out / f"{key}行业_爆款拆解与制作包.md"
    md_path.write_text("\n".join(L), encoding="utf-8")

    if a.html:
        (a.out / f"{key}行业_爆款拆解与制作包.html").write_text(
            render_html(key, prof, data), encoding="utf-8")

    print(f"[industry] {key}: {len(accts)} 账号 / {len(hits)} 爆款 -> {a.out}")
    return 0


def render_html(key: str, prof: dict, d: dict) -> str:
    cards = "".join(
        f"<div class='card'><div class='n'>{x['nickname']}</div>"
        f"<div class='m'>{x['follower'] or '—'} 粉丝 · {x['works']} 作品 · 爆款 {x['hits']}</div></div>"
        for x in d["accounts"])
    quote = "".join(f"<li><span>{g['start']:.0f}s</span>{g['text']}<i>{g['account']}</i></li>" for g in d["golden"])
    topics = "".join(f"<tr><td>{i}</td><td>{t['name']}</td><td>{t['basis']}</td><td>{t['metric']}</td></tr>"
                     for i, t in enumerate(d["topics"], 1))
    cats = "".join(f"<span class='pill'>{k} <b>{v}</b></span>" for k, v in d["comment_cats"])
    hits = "".join(f"<tr><td>{h['account']}</td><td>{h['desc']}</td><td>{h['date']}</td><td class='num'>{h['digg']}</td>"
                   f"<td class='num'>{h['comment']}</td><td class='num'>{h['duration'] or '—'}s</td></tr>"
                   for h in d["hit_list"])
    cta_line = ""
    if d["ctas"] and d["ctas"][0][0] == "无明确引导":
        cta_line = f"<p class='warn'>{d['ctas'][0][1]}/{d['hits']} 条爆款结尾没有承接动作——同行做流量，不做留资。</p>"
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<title>{key}行业·爆款与制作包</title>
<style>
body{{background:#0d1117;color:#e6edf3;font:15px/1.7 "Microsoft YaHei",system-ui;margin:0;padding:40px 6vw}}
h1{{font-size:30px;margin:0 0 6px}}h2{{font-size:19px;margin:38px 0 12px;color:#9ecbff}}
.sub{{color:#8b949e;font-size:13px}}
.cards{{display:flex;gap:12px;flex-wrap:wrap;margin-top:18px}}
.card{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:14px 16px;min-width:190px}}
.card .n{{font-weight:600}}.card .m{{color:#8b949e;font-size:13px;margin-top:4px}}
.kpi{{display:flex;gap:26px;flex-wrap:wrap;margin-top:16px}}
.kpi b{{display:block;font-size:24px;color:#ffd479}}
ul{{list-style:none;padding:0}}li{{background:#161b22;border-left:3px solid #3b82f6;margin:8px 0;padding:8px 12px;border-radius:6px;font-size:14px}}
li span{{color:#ffd479;margin-right:10px}}li i{{float:right;color:#8b949e;font-style:normal;font-size:12px}}
table{{width:100%;border-collapse:collapse;font-size:14px;margin-top:10px}}
th,td{{border-bottom:1px solid #21262d;padding:8px 10px;text-align:left;vertical-align:top}}
th{{color:#8b949e;font-weight:500}}.num{{text-align:right;color:#ffd479}}
.pill{{display:inline-block;background:#161b22;border:1px solid #21262d;border-radius:20px;padding:4px 12px;margin:4px 6px 0 0;font-size:13px}}
.pill b{{color:#ffd479;margin-left:4px}}
.warn{{background:#3d1d1d;border-left:3px solid #f85149;padding:10px 14px;border-radius:6px;font-size:14px}}
</style>
<h1>{key}行业 · 同行爆款与制作包</h1>
<div class="sub">{len(d['accounts'])} 个同行业账号 · {sum(x['works'] for x in d['accounts'])} 条作品 · {d['hits']} 条爆款</div>
<div class="cards">{cards}</div>
<div class="kpi">
  <div><b>{d['duration_median']:.0f}s</b><span class="sub">爆款时长中位</span></div>
  <div><b>{d['collect_ratio']}</b><span class="sub">收藏/点赞</span></div>
  <div><b>{len(d['golden'])}</b><span class="sub">口播原句</span></div>
</div>
<h2>爆款公式</h2>
<p class="sub">开场：{'、'.join(f'{k} {v}' for k, v in d['hooks'])}　｜　收尾：{'、'.join(f'{k} {v}' for k, v in d['ctas'])}</p>
{cta_line}
<p class="sub">客户脑子里只有三件事：{'、'.join(prof['core_pain'])}</p>
<h2>爆款样本</h2>
<table><tr><th>账号</th><th>作品</th><th>发布</th><th>赞</th><th>评论</th><th>时长</th></tr>{hits}</table>
<h2>口播原句</h2><ul>{quote or '<li>样本未出现可复用判断句，需补采</li>'}</ul>
<h2>评论区</h2><p>{cats}</p>
<h2>选题清单</h2>
<table><tr><th>#</th><th>选题</th><th>依据</th><th>验证口径</th></tr>{topics}</table>
<h2>制作纪律</h2>
<p class="sub">{prof['cta']}</p>
<ul><li>验收：有具体数字（钱/平米/工期）；画面能看出是真实现场；有一个人对结果负责；有本地信号</li>
<li>禁忌：{'；'.join(prof['forbidden'])}</li></ul>
</html>"""


if __name__ == "__main__":
    raise SystemExit(main())

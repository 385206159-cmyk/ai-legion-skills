#!/usr/bin/env python3
"""把拆解产物渲染成一份可直接打开/转发的 HTML 报告（离线、无外部依赖）。

用法：
  python dy_report_html.py --work <工作目录> --out <report.html> [--notes <观点层.md>]

数据全部来自 <work>/report/report_data.json，观点层可选来自 --notes。
"""
from __future__ import annotations

import argparse
import html
import json
import pathlib
import re


CSS = """
:root { --bg:#0b1020; --panel:#141b30; --line:#233052; --txt:#e8edf7; --dim:#93a1c4;
        --accent:#5b8cff; --good:#34d399; --warn:#fbbf24; --bad:#f87171; }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--txt);
       font:15px/1.7 "Microsoft YaHei","PingFang SC",system-ui,sans-serif; }
.wrap { max-width:1080px; margin:0 auto; padding:34px 22px 60px; }
h1 { font-size:26px; margin:0 0 6px; letter-spacing:.5px; }
h2 { font-size:19px; margin:34px 0 14px; padding-left:10px; border-left:3px solid var(--accent); }
h3 { font-size:15px; margin:20px 0 8px; color:#c7d4f2; }
.sub { color:var(--dim); font-size:13px; margin-bottom:22px; }
.cards { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; }
.card { background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:14px 16px; }
.card .k { color:var(--dim); font-size:12px; }
.card .v { font-size:24px; font-weight:700; margin-top:4px; }
.card .n { color:var(--dim); font-size:12px; }
table { width:100%; border-collapse:collapse; background:var(--panel);
        border:1px solid var(--line); border-radius:10px; overflow:hidden; font-size:13px; }
th, td { padding:9px 10px; border-bottom:1px solid var(--line); text-align:left; vertical-align:top; }
th { background:#1a2440; color:#aebde0; font-weight:600; white-space:nowrap; }
td.num { text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap; }
.bar { height:6px; background:#26314f; border-radius:4px; min-width:60px; }
.bar > i { display:block; height:6px; background:linear-gradient(90deg,#5b8cff,#8b5cf6); border-radius:4px; }
.tag { display:inline-block; padding:1px 7px; border-radius:999px; font-size:11px; }
.hit { background:rgba(52,211,153,.16); color:var(--good); }
.plain { background:rgba(147,161,196,.14); color:var(--dim); }
.seg { color:var(--dim); font-size:11px; white-space:nowrap; }
blockquote { margin:10px 0; padding:10px 14px; border-left:3px solid var(--accent);
             background:rgba(91,140,255,.08); border-radius:0 8px 8px 0; }
.kw { display:inline-block; margin:3px 6px 3px 0; padding:3px 10px; border-radius:8px;
      background:rgba(91,140,255,.14); color:#bcd0ff; font-size:12px; }
.note { background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:16px 20px; }
.note h3 { color:#fff; }
.foot { margin-top:38px; color:var(--dim); font-size:12px; border-top:1px solid var(--line); padding-top:14px; }
"""


def esc(x):
    return html.escape(str(x or ""))


def pct(a, b):
    return f"{(a / b * 100):.0f}%" if b else "—"


def md_to_html(md: str) -> str:
    """极简 markdown：##/### 标题、- 列表、> 引用、空行分段。"""
    out, in_list = [], False
    for line in md.splitlines():
        s = line.rstrip()
        if not s.strip():
            if in_list:
                out.append("</ul>")
                in_list = False
            continue
        if s.startswith("### "):
            if in_list:
                out.append("</ul>"); in_list = False
            out.append(f"<h3>{esc(s[4:])}</h3>")
        elif s.startswith("## "):
            if in_list:
                out.append("</ul>"); in_list = False
            out.append(f"<h2>{esc(s[3:])}</h2>")
        elif s.startswith("- "):
            if not in_list:
                out.append("<ul>"); in_list = True
            out.append(f"<li>{esc(s[2:])}</li>")
        elif s.startswith("> "):
            out.append(f"<blockquote>{esc(s[2:])}</blockquote>")
        else:
            if in_list:
                out.append("</ul>"); in_list = False
            out.append(f"<p>{esc(s)}</p>")
    if in_list:
        out.append("</ul>")
    return "\n".join(out)


def load_notes(path: str) -> str:
    p = pathlib.Path(path)
    return p.read_text(encoding="utf-8") if p.exists() else ""


def build(work: str, notes: str) -> str:
    root = pathlib.Path(work)
    data = json.loads((root / "report" / "report_data.json").read_text(encoding="utf-8"))
    acc = data.get("account", {})
    stats = data.get("stats", {})
    works = data.get("works", [])
    top = sorted(works, key=lambda w: w.get("digg") or 0, reverse=True)
    stats_top = top[:3]

    nickname = acc.get("nickname") or "未命名账号"
    uid = acc.get("unique_id") or acc.get("short_id") or "未公开"

    cards = [
        ("抓取作品", f"{stats.get('works', len(works))}", "条"),
        ("点赞中位数", f"{stats.get('median_digg', 0)}", "条作品"),
        ("判定爆款", f"{stats.get('hits', 0)}/{stats.get('works', len(works))}", f"爆款率 {pct(stats.get('hits', 0), stats.get('works', len(works)))}"),
        ("评论样本", f"{stats.get('comments_sampled', 0)}", "条（去重后）"),
        ("粉丝 / 获赞", f"{acc.get('follower', '—')} / {acc.get('liked', '—')}", "主页 DOM 读取"),
    ]

    if stats_top:
        cards += [
            ("头部收藏率", pct(stats_top[0].get("collect", 0), stats_top[0].get("digg", 0)),
             "收藏/点赞（第 1 条）"),
            ("头部评论率", f"{max((w.get('comment') or 0) / (w.get('digg') or 1) for w in stats_top) * 100:.0f}%",
             "最高一条评论/点赞"),
        ]

    # 作品表
    rows = []
    max_digg = max((w.get("digg") or 0) for w in top) or 1
    for i, w in enumerate(top, 1):
        digg = w.get("digg") or 0
        width = int(digg / max_digg * 100)
        title = (w.get("desc") or "").splitlines()[0][:34]
        hit = '<span class="tag hit">爆款</span>' if w.get("is_hit") else '<span class="tag plain">常规</span>'
        rows.append(
            f"<tr><td class='num'>{i}</td><td>{esc(title)}<div class='bar'><i style='width:{width}%'></i></div></td>"
            f"<td class='num'>{(w.get('duration') or 0):.1f}s</td>"
            f"<td class='num'>{digg}</td><td class='num'>{w.get('comment') or 0}</td>"
            f"<td class='num'>{w.get('collect') or 0}</td><td class='num'>{w.get('share') or 0}</td>"
            f"<td class='num'>{pct(w.get('collect') or 0, digg)}</td>"
            f"<td class='num'>{pct(w.get('comment') or 0, digg)}</td><td>{hit}</td></tr>"
        )

    # 爆款三段拆解
    blocks = []
    for w in stats_top:
        sents = w.get("sentences") or []
        total = w.get("duration") or 0
        segs = {"开场（0–12s）": [], "展开": [], "收尾（最后 10s）": []}
        for s in sents:
            t = s.get("start", 0)
            e = s.get("end", 0)
            if t < 12:
                segs["开场（0–12s）"].append(s)
            elif total and e > total - 10:
                segs["收尾（最后 10s）"].append(s)
            else:
                segs["展开"].append(s)
        body = []
        for name, items in segs.items():
            if not items:
                continue
            text = "".join(x.get("text", "") for x in items)
            span = f"{items[0]['start']:.0f}–{items[-1]['end']:.0f}s"
            body.append(f"<tr><td class='seg'>{span}<br>{esc(name)}</td><td>{esc(text)}</td></tr>")
        if not body:
            body.append("<tr><td colspan='2' class='seg'>本作品未取得逐句转写</td></tr>")
        blocks.append(
            f"<h3>{esc((w.get('desc') or '').splitlines()[0][:40])}</h3>"
            f"<p class='sub'>{(w.get('digg') or 0)} 赞 / {w.get('comment') or 0} 评 / "
            f"{w.get('collect') or 0} 藏 / {w.get('share') or 0} 转 · {w.get('duration'):.1f}s · "
            f"<a style='color:#8fb0ff' href='{esc(w.get('url'))}'>原片</a> · 中文转写为本机 ASR，个别同音字已校正</p>"
            f"<table><tr><th style='width:170px'>时段</th><th>口播原文</th></tr>{''.join(body)}</table>"
        )

    # 评论区
    cats = data.get("comment_cats", [])
    total_c = sum(c[1] for c in cats) or 1
    cat_rows = "".join(
        f"<tr><td>{esc(c[0])}</td><td class='num'>{c[1]}</td><td class='num'>{c[1] / total_c * 100:.0f}%</td></tr>"
        for c in cats
    )
    kws = "".join(f"<span class='kw'>{esc(k[0])} · {k[1]}</span>" for k in data.get("comment_demand_kw", []))
    hot = data.get("hot_comments", [])[:8]
    hot_html = "".join(
        f"<blockquote>{esc(h.get('text'))} <span class='seg'>· {h.get('digg', 0)} 赞</span></blockquote>"
        for h in hot
    )

    # 选题
    topics = data.get("topics", [])
    topic_rows = "".join(
        f"<tr><td>{esc(t.get('选题'))}</td><td>{esc(t.get('需求原声'))}</td>"
        f"<td class='num'>{t.get('点赞', 0)}</td><td>{esc(t.get('类型'))}</td></tr>"
        for t in topics
    ) or "<tr><td colspan='4' class='seg'>样本里没有足够明确的评论需求，建议加抓评论数</td></tr>"

    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(nickname)} · 账号拆解</title><style>{CSS}</style></head><body><div class="wrap">
<h1>{esc(nickname)} · 账号拆解</h1>
<div class="sub">抖音号 {esc(uid)} · 主页 <a style="color:#8fb0ff" href="{esc(acc.get('profile_url', ''))}">{esc(acc.get('profile_url', ''))}</a></div>
<div class="cards">{''.join(f"<div class='card'><div class='k'>{k}</div><div class='v'>{v}</div><div class='n'>{n}</div></div>" for k, v, n in cards)}</div>

<h2>一、作品数据</h2>
<table><tr><th class="num">#</th><th>标题 / 点赞量级</th><th class="num">时长</th><th class="num">赞</th>
<th class="num">评</th><th class="num">藏</th><th class="num">转</th><th class="num">藏/赞</th><th class="num">评/赞</th><th>判定</th></tr>
{''.join(rows)}</table>

<h2>二、头部作品逐句拆解</h2>
{''.join(blocks)}

<h2>三、评论区画像</h2>
<div class="cards" style="grid-template-columns:1.1fr 1fr">
<div class="card"><div class="k">样本分类（{stats.get('comments_sampled', 0)} 条去重）</div>
<table style="margin-top:8px"><tr><th>类型</th><th class="num">条数</th><th class="num">占比</th></tr>{cat_rows}</table></div>
<div class="card"><div class="k">可直接承接的需求词</div><div style="margin-top:10px">{kws or '<span class="seg">未提取到明确需求词</span>'}</div>
<div class="k" style="margin-top:16px">高赞原声</div></div>
</div>
{hot_html}

<h2>四、高价值选题（带评论依据）</h2>
<table><tr><th>选题</th><th>依据（评论原声）</th><th class="num">赞</th><th>类型</th></tr>{topic_rows}</table>

<h2>五、观点层</h2>
<div class="note">{md_to_html(notes) if notes.strip() else "<p>未提供观点层文件。</p>"}</div>

<div class="foot">数据采集于本机、免登录抓取：作品 {stats.get('works', 0)} 条、评论 {stats.get('comments_sampled', 0)} 条去重、
头部 {len(stats_top)} 条完整转写。收藏率/评论率均为「收藏或评论 ÷ 点赞」，口径为单条作品。
未登录状态下评论深度受限，粉丝数与抖音号取自主页 DOM，个别账号可能显示未公开。
本报告不含发布、投放、私信能力。</div>
</div></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--notes", default="")
    a = ap.parse_args()
    html_text = build(a.work, load_notes(a.notes) if a.notes else "")
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_text, encoding="utf-8")
    print(f"[html] {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

